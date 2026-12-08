# Video script (NLP module): Vietnamese Feedback Copilot

**Brief:** [docs/brief/nlp_module.txt](brief/nlp_module.txt). **Audience:** the course instructor (technical).
**Length:** about 9 minutes (brief: 5–10). **Order required by the brief:** problem, data, method, results, errors and
lessons, then a live demo.
**Format:** screen recording of `docs/slides/nlp.html` (full screen, `F11`), then the demo; voice-over in Vietnamese.
Every number is on a slide and comes from `runs/` (sources in `docs/report.md`). Don't add numbers while speaking.

The capstone version (leadership audience, 8–12 min) is a separate file: [video_script.md](video_script.md).

## Before recording

1. Start Ollama, then `docker compose up -d` (or `uvicorn src.api:app --port 8000` + `python -m src.demo`).
2. **Warm up:** send one reply request first. The first call loads all three models (about 47 s in the Docker test).
3. Open `http://localhost:7861` (model inspector). Rehearse the two demo comments once so the replies are cached.
4. Slide 9 shows the hand-checked faithfulness (10 of 20); the line below says it.
5. Above 10 minutes: cut the optional API step in the demo first, then shorten slide 11.

---

## Script

### Slide 1: Title (0:00–0:15)
> "Chào thầy/cô, em là Phúc. Đề tài của em là Vietnamese Feedback Copilot: phân loại phản hồi khách hàng tiếng Việt
> theo khía cạnh bằng PhoBERT fine-tune, và soạn câu trả lời dựa trên chính sách cửa hàng bằng RAG với một LLM tự host."

### Slide 2: Problem statement (0:15–1:00)
> "Người dùng là đội chăm sóc khách hàng của một cửa hàng điện thoại online. Với mỗi bình luận, hệ thống tìm các khía
> cạnh được nhắc tới (pin, camera, dịch vụ...), xem có ý tiêu cực không, chuyển cho đúng bộ phận và soạn nháp trả lời.
> Em đo thành công bằng năm metric, mỗi cái có lý do. Macro-F1 vì đây là bài multi-label mất cân bằng, nhãn hiếm phải
> được tính ngang nhãn phổ biến. Recall của nhãn tiêu cực, vì bỏ sót một khách đang bực là lỗi đắt nhất. Tỉ lệ ticket
> tự động xử lý được ở mức chính xác từ 90% trở lên, vì đó là thứ thật sự dùng được. Recall@k và tỉ lệ trích dẫn đúng
> cho phần trả lời. Và latency p95 trên CPU, mục tiêu dưới 300 ms."

### Slide 3: Pipeline (1:00–1:35)
> "Luồng xử lý có năm bước: làm sạch và che thông tin cá nhân, tách từ bằng VnCoreNLP; PhoBERT dự đoán 10 khía cạnh
> cộng một nhãn tiêu cực; luật nghiệp vụ chuyển sang bộ phận và độ ưu tiên; một cổng độ tin cậy quyết định tự động hay
> chuyển người; cuối cùng retrieval lấy 5 đoạn chính sách và Qwen 2.5 7B chạy local viết câu trả lời có trích dẫn.
> Huấn luyện làm offline trên Kaggle, còn phục vụ là một service FastAPI chạy CPU."

### Slide 4: Data (1:35–2:25)
> "Dữ liệu là UIT-ViSFD: hơn 11 nghìn review điện thoại thật, em giữ nguyên split chính thức: 7.786 train, 1.112 dev,
> 2.224 test. Mọi tham số em chỉ chỉnh trên dev, test chỉ dùng để báo cáo.
> Dữ liệu mất cân bằng mạnh: GENERAL có trong 62% bình luận, còn STORAGE chỉ 1,2%, tức 91 mẫu.
> Em xử lý bằng hai cách: báo cáo macro-F1 chứ không chỉ micro, và chỉnh ngưỡng riêng cho từng nhãn trên dev.
> Em không tăng cường dữ liệu, vì với tiếng Việt, paraphrase hay back-translation có thể làm đổi khía cạnh của câu, và
> sẽ phải kiểm tra tay. Class weights em có lên kế hoạch nhưng chưa kịp làm."

### Slide 5: Method (2:25–3:15)
> "Em kết hợp cả hai hướng của đề. Phân loại: full fine-tune PhoBERT-base, multi-label với 11 đầu ra sigmoid và loss BCE.
> Learning rate 2e-5, batch 16 trên hai GPU T4, 5 epoch, train mất khoảng 9 phút. Em chọn PhoBERT vì nó được pretrain
> trên tiếng Việt và đủ nhỏ để chạy CPU.
> Phần trả lời dùng Qwen 2.5 7B tự host qua Ollama. Phần 'huấn luyện' ở đây là thiết kế prompt và kiểm soát đầu vào, đầu ra:
> che thông tin cá nhân trước khi gửi, ép output theo JSON schema, temperature 0, và sau đó code kiểm tra trích dẫn.
> Tự host thì không tốn phí API, và dữ liệu khách không ra khỏi máy."

### Slide 6: Evaluation (3:15–3:55)
> "Trên test, PhoBERT có tách từ thắng baseline TF-IDF ở mọi metric chính: micro-F1 0,896 so với 0,850.
> Đây là thí nghiệm có kiểm soát: chỉ đổi bộ tách từ, micro-F1 tăng 2,2 điểm, đúng như kỳ vọng vì PhoBERT được pretrain
> trên văn bản đã tách từ.
> Nhưng có một chỗ thua: STORAGE. Với 91 mẫu, PhoBERT không bao giờ đủ tự tin để dự đoán nhãn này, F1 bằng 0, trong khi
> baseline bắt được từ khoá như 'bộ nhớ'."

### Slide 7: Error analysis (3:55–4:50)
> "Em không chỉ nhìn con số tổng. Chia theo nhóm thì lỗi tập trung ở bình luận dài: dưới 100 ký tự sai 23%, từ 200 đến 400
> ký tự sai 42%, vì bình luận dài nhắc nhiều khía cạnh hơn. Bình luận 1 sao sai 40%, so với 29% ở 5 sao.
> Em đọc tay 25 lỗi: 8 là nhãn gốc sai, 7 là ranh giới mơ hồ của nhãn GENERAL, chỉ 4 là lỗi rõ ràng của mô hình.
> LIME cũng cho thấy chữ 'ổn' và 'nói chung' kéo mô hình về GENERAL. Kết luận: giới hạn ở chất lượng nhãn, không phải
> ở kích thước mô hình."

### Slide 8: Improvement 1, thresholds (4:50–5:25)
> "Từ phân tích lỗi, em thấy một số nhãn bị dự đoán thiếu. Cải tiến thứ nhất là chỉnh ngưỡng riêng cho từng nhãn trên dev,
> không cần train lại. Macro-F1 tăng từ 0,794 lên 0,804, recall tiêu cực từ 93,2 lên 95,3%, và nhãn dịch vụ từ 74 lên
> 83,5%. Nhưng STORAGE vẫn không cứu được: ngưỡng không sửa được một nhãn mà mô hình chưa học."

### Slide 9: Improvement 2, prompts (5:25–6:15)
> "Cải tiến thứ hai là prompt. Em thử bốn phiên bản trên dev. Mỗi phiên bản sửa một lỗi em đọc thấy ở phiên bản trước:
> v2 làm hỏng lời chào, v3 sửa lời chào nhưng lại làm 25% câu trả lời lặp lại token che như [PHONE]. Lý do là chính
> quy tắc 'đừng nhắc [PHONE]' đã đưa chữ đó vào prompt. v4 chỉ thêm quy tắc này khi bình luận thật sự có token che, và
> hết lỗi.
> Trên 20 bình luận test, 95% câu trả lời qua kiểm tra trích dẫn, không rò rỉ, khoảng 6 giây một câu. Nhưng khi chấm tay
> từng ý, chỉ 10 trên 20 câu hoàn toàn đúng với chính sách. Lỗi nặng nhất là đảo điều kiện, ví dụ nói 'sau 12 tháng'
> thay vì 'trong 12 tháng'. Nghĩa là trích dẫn đúng chưa chắc đã nói đúng, nên nhân viên phải đọc mọi bản nháp. Và em nói thẳng: v1 đã chạy trên test trước, nên số test của v4
> không hoàn toàn sạch."

### Slide 10: Own idea 1, confidence gate (6:15–6:50)
> "Ý tưởng riêng thứ nhất: mô hình chỉ đúng hoàn toàn 68% ticket, không ai dám cho chạy một mình. Nên em tính độ tin cậy
> theo bộ phận chứ không theo từng nhãn: nhầm hai khía cạnh cùng một bộ phận thì không phải lỗi. Với ngưỡng chọn trên dev,
> hệ thống tự xử lý 19,3% ticket test với độ chính xác 92,1%, và chỉ một bình luận tiêu cực lọt qua mà không ai đọc.
> Cách tính cũ theo nhãn chỉ tự động được 12%."

### Slide 11: Own idea 2, alert (6:50–7:15)
> "Ý tưởng thứ hai: đếm số lần chê mỗi khía cạnh theo tuần, cảnh báo khi vượt trung bình 8 tuần trước cộng 2 độ lệch chuẩn.
> So với cùng luật chạy trên nhãn thật, precision 0,68, recall 0,67. Điểm yếu: trung vị chỉ 2 bình luận một tuần, nên dùng
> tỉ lệ sẽ tốt hơn đếm số."

### Slide 12: Deployment (7:15–7:45)
> "Triển khai: FastAPI với hai endpoint triage và reply, demo Gradio, đóng gói Docker. Latency p95 trên 2 luồng CPU là
> 139 ms, đạt mục tiêu 300 ms mà chưa cần ONNX. Batch 16 lại chậm hơn vì padding. LLM mất khoảng 6 giây một câu trên GPU
> laptop. Nếu LLM tắt, API vẫn trả kết quả phân loại. Em chưa làm load test và dashboard giám sát."

### Slide 13: Lessons (7:45–8:25)
> "Bài học của em: một con số tổng che mất quyết định thật, cái cổng độ tin cậy mới là sản phẩm. Chất lượng nhãn giới hạn
> độ chính xác trước cả kích thước mô hình. Nhãn hiếm cần thêm dữ liệu, chỉnh ngưỡng không đủ. Quy tắc trong prompt có thể
> phản tác dụng, nên output LLM phải được kiểm tra bằng code. Và lần sau em sẽ khoá test sớm hơn và chạy nhiều seed.
> Bước tiếp theo: tự động kiểm tra từng ý của câu trả lời, hiệu chỉnh trên 20 nhãn tay, so sánh với LLM phân loại zero-shot, xử lý STORAGE, che tên bằng NER, và quan trọng nhất
> là thử trên ticket thật, vì review không phải ticket."

### Slide 14 + live demo (8:25–9:40)
Switch to the **model inspector**, `http://localhost:7861`, with "Soạn nháp trả lời" ticked.

**Comment 1** (first example under the input box):
`Mua máy được 3 ngày pin tụt nhanh, nhân viên không cho đổi máy. Shop hoàn tiền cho tôi đi!`
- Expected: **Chuyển nhân viên xử lý**, **High**. In the table, BATTERY, SER&ACC and NEG are above their thresholds
  and GENERAL is below. Confidence is 0.618, below τ = 0.6452. Cited `pin-va-sac#1`.
- Point at, in order: the threshold table, the τ line, then scroll to the raw JSON.
> "Đây là cách mô hình quyết định. Mỗi nhãn có ngưỡng riêng tune trên dev. Ví dụ SER&ACC có ngưỡng 0,3 thay vì 0,5: đó là
> ngưỡng cho F1 tốt nhất trên dev, và nhờ nó mà bắt được nhiều lời phàn nàn dịch vụ hơn (slide 8). Pin, dịch vụ và tiêu cực vượt ngưỡng nên ưu tiên cao. Độ tin cậy định tuyến
> nằm dưới τ, nên ticket chuyển cho người. τ là ngưỡng em chọn trên dev để phần tự động đạt từ 90% đúng trở lên.
> Phía dưới là JSON thô: LLM bị ép trả đúng schema, có id đoạn chính sách được trích, và guardrail kiểm tra id đó có
> nằm trong top-5 đã truy xuất."

**Comment 2** (type it): `Máy đẹp, pin trâu, chụp ảnh rất nét, giao hàng nhanh. Rất hài lòng!`
- Expected: **Tự động xử lý**, Normal. Five aspects pass, NEG does not, confidence about 0.66, just above τ.
> "Một lời khen: năm khía cạnh vượt ngưỡng, không có tiêu cực, độ tin cậy vừa trên τ nên tự động định tuyến. Bản nháp
> cảm ơn vẫn chờ nhân viên duyệt, vì chỉ 10 trên 20 bản nháp đúng hoàn toàn."

Optional, if time: open `http://localhost:8000/docs`.
> "Cùng pipeline này là một API mà hệ thống khác gọi được."

### Close (9:40–9:50)
> "Toàn bộ code, cấu hình, log thí nghiệm và mọi con số đều nằm trong repo. Em cảm ơn thầy/cô."

---

## If something goes wrong
- **Reply empty, reason `reply_unavailable`:** Ollama isn't running; triage still works. Say so; it is the fallback.
- **Comment 2 not auto-handled:** check the text; its confidence (0.66) is close to the gate (0.645).
