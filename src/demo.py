"""PRD FR-6.3 Gradio demo; talks to the API over HTTP (start `uvicorn src.api:app --port 8000` first).

  python -m src.demo            # http://localhost:7860   (API_URL env var overrides the API address)
"""
from __future__ import annotations

import os

import gradio as gr
import httpx

API = os.environ.get("API_URL", "http://localhost:8000")

# Two hand-written tickets that exercise the human-review rules (refund keyword, service complaint).
SYNTHETIC = [
    "Mua máy được 3 ngày pin tụt nhanh, nhân viên không cho đổi máy. Shop hoàn tiền cho tôi đi!",
    "Đặt hàng online 1 tuần rồi vẫn chưa giao, gọi tổng đài không ai nghe máy",
]
TEST_IDX = [184, 943, 1389, 2036]  # same rows as runs/reply_qwen25_7b_seed42/review.csv


def examples() -> list[str]:
    try:  # real reviews are read at runtime from data/raw, never copied into the repo
        from .data import load_split
        test = load_split("test")["text"]
        return SYNTHETIC + [test[i] for i in TEST_IDX]
    except Exception:
        return SYNTHETIC


def run(text: str, with_reply: bool):
    try:
        r = httpx.post(f"{API}/v1/{'reply' if with_reply else 'triage'}", json={"text": text}, timeout=300)
    except httpx.HTTPError as e:
        return {}, f"**API không phản hồi** ({API}): {e}", "", ""
    if r.status_code != 200:
        return {}, f"**Lỗi {r.status_code}:** {r.text}", "", ""
    d = r.json()
    gate = "**Chuyển nhân viên xử lý**" if d["needs_human"] else "**Tự động xử lý**"
    reasons = ", ".join(f"`{x}`" for x in d["hitl_reasons"]) or "không có"
    summary = (f"{gate}\n\n| | |\n|---|---|\n| Bộ phận | {', '.join(d['teams'])} |\n"
               f"| Ưu tiên | **{d['priority']}** (P(tiêu cực) = {d['neg_prob']:.2f}) |\n"
               f"| Chủ đề | {', '.join(d['predicted_aspects']) or '—'} |\n"
               f"| Độ tin cậy định tuyến | {d['confidence']:.3f} |\n| Lý do chuyển người | {reasons} |\n"
               f"| Thời gian | {d['latency_ms']:.0f} ms · {d['model_version']} |")
    cites = "\n\n".join(f"<details><summary><b>{c['chunk_id']}</b> — {c['title']}</summary>\n\n{c['text']}\n</details>"
                        for c in d.get("citations", []))
    return d["aspects"], summary, d.get("reply_vi") or "", cites or ("_Chưa soạn trả lời._" if not with_reply else "_Không có trích dẫn._")


with gr.Blocks(title="Vietnamese Feedback Copilot") as demo:
    gr.Markdown("# Vietnamese Feedback Copilot\nPhân loại bình luận khách hàng, định tuyến, và soạn nháp trả lời "
                "dựa trên chính sách của cửa hàng **hư cấu** PhoneHub VN. Bản nháp luôn cần nhân viên duyệt.")
    with gr.Row():
        with gr.Column():
            text = gr.Textbox(label="Bình luận của khách", lines=5)
            with_reply = gr.Checkbox(value=True, label="Soạn nháp trả lời (Ollama, ~10 s)")
            btn = gr.Button("Phân tích", variant="primary")
            gr.Examples(examples(), inputs=text)
        with gr.Column():
            summary = gr.Markdown()
            aspects = gr.Label(label="Xác suất theo chủ đề", num_top_classes=10)
    reply = gr.Textbox(label="Nháp trả lời", lines=5)
    cites = gr.Markdown(label="Trích dẫn chính sách")
    btn.click(run, [text, with_reply], [aspects, summary, reply, cites])

if __name__ == "__main__":
    demo.launch()
