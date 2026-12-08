# Video script: Vietnamese Feedback Copilot

**Audience:** company leadership (assignment brief). **Length:** about 11 minutes (brief: 8–12).
**Format:** screen recording of `docs/slides/index.html`, then the live demo; voice-over throughout.
Lines are written in English; deliver them in Vietnamese if the course expects it, keeping the numbers unchanged.
Every number below is on a slide and comes from `runs/` (sources in `docs/report.md`).

## Before recording (checklist)

1. Start Ollama, then the stack: `docker compose up -d` (or `uvicorn src.api:app --port 8000` + `python -m src.demo`).
2. **Warm up.** Send one reply request before recording. The first call loads PhoBERT, the embedding model and the
   LLM: it took about 47 s in the Docker test; later replies take about 6–10 s.
3. Open `http://localhost:7860` (agent inbox) in one tab and `docs/slides/index.html` (full screen, `F11`) in another.
4. Rehearse the demo once (load, triage, click rows 1 and 2, the happy comment), so the replies are cached.
5. Close other apps; LLM replies are slower when the GPU is busy.
6. Slides 7 and 11 show the hand-checked faithfulness (10 of 20 drafts fully supported); the lines below say it.

---

## Script

### Slide 1: Title (0:00–0:20)
> "Hi, I'm Phuc. This is Vietnamese Feedback Copilot: a system that sorts customer feedback to the right team, flags
> what is urgent and drafts a reply based on the shop's policy, while keeping a person in charge of anything uncertain."

### Slide 2: The problem (0:20–1:20)
> "Today, every customer comment is handled by hand. An agent reads it, decides which team should take it (tech support,
> logistics, sales or product), judges how urgent it is, and types a reply that matches our policies.
> The costly mistake is missing an angry customer.
> We don't have real company data, so this number is an assumption, and the slide says so: at 10,000 comments a month
> and a minute and a half each, that's about 250 agent-hours a month spent only on sorting."

### Slide 3: How it works (1:20–2:10)
> "One comment goes in. The system cleans it and splits it into Vietnamese words. A fine-tuned Vietnamese language
> model, PhoBERT, finds which of 10 topics it mentions and whether anything is negative.
> Simple business rules turn that into teams and a priority. Rules the business can change without retraining.
> Then a gate decides: if the model is confident, it's handled automatically; if not, or if it's risky, it goes to an
> agent with the reason. Finally, it masks personal data, finds the matching policy, and a local language model drafts a reply that must cite it.
> It was trained on about 11,000 real Vietnamese phone reviews, and it runs on an ordinary CPU."

### Slide 4: Headline result (2:10–3:25)
> "Here's the honest headline. On data the system never saw during development, it handles **19.3%** of comments with no
> human, and on those it gets team and priority fully right **92.1%** of the time. Out of 2,224 comments, only **one**
> negative comment slipped through without a person seeing it.
> Why not automate everything? Because without the gate, the model is fully right on only 68% of comments, and nobody
> should let that run alone. So the other 81% go to an agent, but already sorted, with the reasons and a draft.
> We picked the gate setting on separate development data, then applied it once to the test data, so this isn't tuned to look good."

### Slide 5: Model choice (3:25–4:15)
> "We started with a classic keyword-based model: 58% fully correct. The Vietnamese language model gets 62% without
> word segmentation and 67% with it. That was a controlled experiment: only segmentation changed, and it was worth the
> extra Java dependency.
> One honest note: the rarest topic, storage, only 1% of the data, is never learned by the big model. The simple
> baseline actually does better there."

### Slide 6: Improvement (4:15–4:55)
> "The improvement cost nothing: instead of one 50% cut-off for every topic, we tuned one per topic on development data.
> No retraining. It mainly catches more of what matters: negative comments caught went from 93 to 95%, and service
> complaints from 74 to 84%."

### Slide 7: Reply drafts (4:55–5:45)
> "For replies, we wrote eight policy documents for a fictional shop, PhoneHub VN. The search finds 95% of the relevant
> policy sections in its top five. The language model is told never to promise refunds, compensation or dates, and a
> draft that cites nothing, or cites something it wasn't given, goes to a person.
> On 20 test comments, 95% passed that check, all used the right polite greeting, and none leaked masked personal data.
> A draft takes about six seconds.
> But passing that check doesn't make a draft right. When we checked every sentence by hand, only 10 of 20 drafts were
> fully backed by the policy. The worst mistakes flip a condition, like 'after 12 months' instead of 'within 12 months'.
> So a person reads every draft before it goes out."

### Slide 8: Responsible AI (5:45–6:30)
> "This is built to hand over, not take over. Low confidence, service complaints, threats of legal action or going to the
> press, and off-topic comments always go to a person, and the agent sees why.
> Phone numbers, emails and ID numbers are masked before anything is logged or sent to the language model. Names are not
> yet. And a fairness check: one-star and long comments are routed wrong more often, 40% against 29% for five-star.
> The angriest customers are exactly the ones who need the human path."

### Slide 9: Running it (6:30–7:10)
> "It's fast and cheap. Sorting a comment takes under 140 milliseconds on two CPU threads, well under our 300 millisecond
> target. There are no API fees, because the reply model runs locally. One command starts everything.
> Again an assumption: at 10,000 comments a month, handling 19% automatically saves about 48 agent-hours of sorting a month,
> before counting any time saved by the drafts, which we haven't measured."

### Slide 10: Own idea, early warning (7:10–7:50)
> "My own addition is an early-warning alert. Every week we count negative mentions per topic, and raise an alert when a
> week is unusually high compared with the previous two months. Driven by the model's predictions, it matches the alerts
> from the true labels about two times in three. The point: catch something like a battery problem after a software
> update before it turns into a wave of returns."

### Slide 11: Limits and risks (7:50–8:40)
> "What this does not prove yet. First, these are product reviews, not support tickets: real tickets have refunds, order
> numbers and legal threats that this data barely contains. Second, most work still goes to people. The value is sorting
> and drafting, not replacing agents. Third, the labels are noisy: when I hand-checked 25 errors, most were label problems,
> only 4 were clear model mistakes. Only half the drafts are fully correct, names and addresses aren't masked, and every result is from one
> training run."

### Slide 12 + live demo (8:40–11:10)
> "Let me show it running."

Switch to the demo tab: **agent inbox**, `http://localhost:7860`, tab "Hộp thư CSKH".

**Step 1: a morning's inbox.** Click **"Nạp bình luận mẫu"**. It loads 22 comments: the 2 hand-written tickets
below and 20 real test reviews. Then click **"Phân loại cả lô"**.
- Expected: a summary line (how many handled automatically, how many sent to an agent, how many High) and a queue
  sorted **High first**, with team, auto or agent, and the reasons.
> "This is what an agent sees in the morning. Twenty-two comments, sorted in a fraction of a second. The urgent ones are at
> the top, every one already has a team, and the agent sees why each was sent to a person. A few are handled automatically.
> On this small sample the share is a bit different from the 19% we measured on the full test set, which is the number to trust."

**Step 2: the refund demand** (row 1 of the queue):
`Mua máy được 3 ngày pin tụt nhanh, nhân viên không cho đổi máy. Shop hoàn tiền cho tôi đi!`
Click the row. A draft appears below it (a few seconds).
- Expected: **Chuyển nhân viên xử lý**, **High**, teams CS/Logistics + Tech support, four reasons:
  `low_confidence`, `service_complaint`, `risk_keyword:hoàn tiền`, `llm_requested_human`. Cited policy: `pin-va-sac#1`.
- Point at: the reasons, the draft, then open the cited policy below it.
> "An angry customer asking for a refund. It goes to a person, and the agent sees four reasons why. One of them is the
> language model itself asking for a human. The draft doesn't promise a refund. It points to the policy section, which
> the agent can open right here and must approve before anything is sent."

**Step 3: late delivery** (row 2): `Đặt hàng online 1 tuần rồi vẫn chưa giao, gọi tổng đài không ai nghe máy`
- Expected: **High**, CS/Logistics only, to a human (`low_confidence`, `service_complaint`). Cited policy: `giao-hang#3`.
> "A delivery complaint goes straight to logistics, high priority, with a draft based on the shipping policy."

**Step 4: a happy customer** (tab **"Một ticket"**, type it):
`Máy đẹp, pin trâu, chụp ảnh rất nét, giao hàng nhanh. Rất hài lòng!`
- Expected: **Tự động xử lý**, Normal priority, routing confidence about 0.66 (just above the gate).
> "Positive and confident: routed automatically, with a thank-you draft ready for an agent to approve."

Optional, if time: open `http://localhost:8000/docs` to show that the same thing is an API another system can call.

Back to slide 12:
> "To take this to production: label a sample of real tickets, run it in shadow mode next to agents first, add name
> masking and a legal review of data handling, and monitor drift and agent corrections, retraining monthly."

### Close (11:10–11:30)
> "In short: about one in five comments handled automatically at 92% accuracy, the rest sorted and drafted for an agent,
> with a person always in charge of the uncertain and risky ones. Everything, including every number, is in the
> repository. Thank you."

---

## If something goes wrong while recording
- **Reply box empty, reason `reply_unavailable`:** Ollama isn't running. Triage still works; say "the reply model is
  offline, so it falls back to sorting only", which is a real feature.
- **First reply very slow:** you skipped the warm-up; cut the wait in editing.
- **Clicking a row does nothing:** wait for the triage to finish first; the draft appears under the table.
- **Happy comment not auto-handled:** check the text was typed exactly; its confidence (0.66) is close to the gate (0.645).
