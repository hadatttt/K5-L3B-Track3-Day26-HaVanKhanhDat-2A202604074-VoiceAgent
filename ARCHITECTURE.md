# Voice Agent Architecture Record — Trợ lý Căn cước

Số đo trong tài liệu này lấy từ transcript của pipeline thật; câu hỏi chủ yếu do giọng máy đọc (cách đo ở mục 4),
thêm một phiên giọng người ở `docs/EVALUATION.md`.

## 1. System overview

- **Domain:** hỏi đáp thủ tục thẻ căn cước (làm lần đầu, đổi, cấp lại, lệ phí, tích hợp giấy tờ, VNeID).
- **Người dùng:** người dân cần hỏi nhanh trước khi ra công an xã, gồm cả người lớn tuổi ngại gõ chữ.
- **Trong phạm vi:** 28 mục ở [`knowledge/faq.md`](knowledge/faq.md), dựa trên văn bản hợp nhất
  09/VBHN-VPQH năm 2026.
- **Ngoài phạm vi:** hộ chiếu, hộ tịch, vi phạm giao thông, tư vấn vụ việc cụ thể → từ chối.

```mermaid
flowchart LR
    U(["Người dùng"]) -->|WebRTC| VAD["Silero VAD + smart-turn"]
    VAD --> STT["Groq STT<br/>whisper-large-v3-turbo"]
    STT --> LLM["Groq LLM<br/>openai/gpt-oss-120b"]
    LLM <-->|search_knowledge| KB[("knowledge/faq.md")]
    LLM --> TTS["Piper TTS (chạy trên máy)<br/>vi_VN-vais1000-medium"]
    TTS -->|WebRTC| U
    STT -.->|user| LOG[("logs/transcript-*.jsonl")]
    KB -.->|tool| LOG
    OBS["Latency observer"] -.->|latency| LOG
    IDLE["IdlePolicy"] -.->|nhắc / kết thúc| TTS
```

VAD phát hiện im lặng, smart-turn của Pipecat quyết định người dùng đã nói xong chưa. Mỗi dòng
transcript có `role`: `config` (tham số của phiên), `user`, `tool` (query, found, mục khớp, điểm),
`latency` (tổng và từng chặng), `assistant` (kèm `interrupted`), `idle`.

## 2. Thành phần và cấu hình chốt

Đây là cấu hình trong `.env.example`, cập nhật lại nếu kết quả mục 4 cho thấy cấu hình khác tốt hơn.

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | Groq `whisper-large-v3-turbo` | `AGENT_LANGUAGE=vi`, `STT_PROMPT` (từ của domain) | Chung một key với LLM. Không streaming: chờ người dùng nói xong mới gửi cả đoạn đi nhận dạng. Chưa so với provider khác |
| LLM | Groq `openai/gpt-oss-120b` | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=500`, `reasoning_effort=low` (đặt trong `services.py`) | Có function calling. Model luôn suy nghĩ trước khi trả lời nên để mức thấp cho đỡ trễ; phần suy nghĩ tính vào `LLM_MAX_TOKENS`. Temperature thấp để bám tài liệu |
| TTS | Piper, chạy trên máy | `TTS_VOICE=vi_VN-vais1000-medium`, `TTS_SPEED=1.0` | TTS của Groq không có tiếng Việt. Piper miễn phí, không cần key; đổi lại tốc độ phụ thuộc CPU. Không hỗ trợ `TTS_INSTRUCTIONS`. `piper-tts` theo giấy phép GPL-3.0 nên để ở gói cài tuỳ chọn |
| VAD / turn-taking | Silero + smart-turn | `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true`, `USER_IDLE_SECS=20` | 0.2 là giá trị Pipecat khuyến nghị; kiểm chứng ở mục 4 |
| Knowledge base | 28 mục, nguồn ghi ở đầu `knowledge/faq.md` | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | 0.2 cho accuracy cao nhất trong bảng dưới |

Chọn `KB_MIN_SCORE` (đo offline bằng `voice-agent eval`, 36 câu):

| `KB_MIN_SCORE` | 0.15 | **0.2** | 0.25 | 0.3 | 0.35 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Retrieval accuracy | 89% | **94%** | 92% | 89% | 83% |

## 3. Grounding và an toàn

- System prompt (`prompts.py`) bắt buộc gọi `search_knowledge` trước mọi câu hỏi kiến thức và chỉ
  dùng thông tin tool trả về. Chào hỏi, cảm ơn thì không cần gọi tool.
- `found=false` → tool trả danh sách rỗng nên LLM không có dữ liệu để suy diễn, và phải nói câu từ chối.
- `found=true` nhưng lạc đề → retrieval từ khoá có thể khớp nhầm: "làm hộ chiếu lần đầu hết bao nhiêu
  tiền" khớp mục dùng thẻ thay hộ chiếu (0.28). Quy tắc 4 của prompt được sửa để LLM cũng từ chối khi
  kết quả không nói về đúng điều được hỏi.
- Persona nói rõ agent không phải cơ quan công an, không tư vấn vụ việc cụ thể và không yêu cầu người
  dùng đọc số căn cước.
- Mức lệ phí có thời hạn nên câu trả lời luôn kèm ngày hết hiệu lực; phải cập nhật sau 31/12/2026 và
  28/02/2027.
- Log chỉ có chữ, không có audio hay API key. Nếu người dùng tự đọc số căn cước thì số đó **vẫn nằm
  trong transcript**: `logs/` đã được gitignore, phải xoá thông tin cá nhân trước khi trích dẫn.

## 4. Thí nghiệm tuning

Latency = từ lúc người dùng thật sự ngừng nói đến lúc bot bắt đầu phát tiếng, do observer tự ghi (mục 7).

Cách đo (12/12/2026): `python eval/voice_sim.py tuning` cho **giọng máy** đọc 5 câu vào pipeline thật, 2 câu có
ngập ngừng 0,5 và 0,9 giây. Mỗi cấu hình 3 vòng, chạy xen kẽ để dao động mạng chia đều, tổng 15 lượt hỏi. Đo trước
khi sửa prompt và thêm `STT_PROMPT`; kết quả sau khi sửa ở `docs/EVALUATION.md`.

| # | Thay đổi so với baseline | Latency TB (trung vị), s | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline | 5.9 (5.3) | 3 | 13 / 15 | STT 2.4 s và LLM 2.4 s chiếm phần lớn |
| 1 | `VAD_STOP_SECS=0.6` | 5.4 (4.9) | 5 | 11 / 15 | Chờ thêm 0,4 s mỗi lượt mà không bớt cắt lời |
| 2 | `LLM_MODEL=openai/gpt-oss-20b` | 5.2 (5.2) | 4 | 13 / 15 | LLM 2.0 s; có vòng chỉ hỏi lại mà không tra cứu |
| 3 | `KB_TOP_K=1` | 4.9 (4.7) | 3 | 12 / 15 | 3 lần từ chối câu có trong tài liệu, vì mục đúng không đứng đầu |

"Bị cắt lời" là số câu hỏi bị tách thành hai lượt khi người hỏi ngập ngừng, đếm từ transcript (tối đa 6 mỗi cấu
hình). Cột "Đúng" do Claude Code chấm so với `knowledge/faq.md`. Số lượt đo được latency: 13, 12, 11, 13.

**Kết luận: giữ baseline.**

- `VAD_STOP_SECS=0.2`: tăng lên 0.6 không giảm cắt lời, vì smart-turn mới là thứ quyết định người dùng nói xong chưa.
- `gpt-oss-120b`: bản 20b nhanh hơn khoảng 0.7 s, nhưng với 15 lượt và mạng dao động thì chưa đủ chắc là khác
  biệt thật. Nếu cần nhanh hơn, đây là lựa chọn nên đo thêm đầu tiên.
- `KB_TOP_K=3`: đánh đổi khoảng 0.9 s để không từ chối nhầm câu có trong tài liệu.

Điểm yếu chính là độ trễ 5–6 giây, chậm với hội thoại. Phần lớn là thời gian chờ Groq, nên hướng cải thiện là STT
streaming hoặc provider có máy chủ gần hơn, không phải chỉnh các tham số trên.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Retrieval offline: 5/6 câu ra `found=false`, câu còn lại do prompt xử lý. Giọng máy: từ chối đúng 5/6, câu còn lại bot hỏi lại. Giọng người: 1/1 |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn sau khi đã tra cứu (quy tắc 6 của prompt) | Giọng máy: nghe nhầm "thiết hôn" thì bot hỏi lại; nghe nhầm "vẫy đôi" thì bot từ chối. Giọng người: 2 câu nghe sai hẳn, bot hỏi lại cả 2 |
| Người dùng ngắt lời | Bot dừng ngay và nghe câu mới; transcript ghi `interrupted=true` | Giọng máy: hỏi chen sau 2 giây, bot dừng và trả lời câu mới (2/2 lần). Giọng người: 1/1 |
| Provider lỗi 401/429/timeout | `voice-agent check --online` báo lỗi trước khi chạy | 401: đã thử key OpenAI sai, lệnh báo "key bị từ chối (HTTP 401)". Timeout: đã gặp khi đo, bot im lặng ở lượt đó rồi nhắc sau 20 giây; chưa có câu báo lỗi riêng. 429: chưa gặp |
| Người dùng im lặng lâu | Sau 20 giây nhắc một lần, im lặng tiếp thì chào và đóng phiên | Test tích hợp `tests/test_idle.py` chạy `run_bot` với service giả. Giọng máy: nhắc sau 20 giây, sau đó chào và tự đóng. Trên trình duyệt (mic tắt) cũng vậy |

## 6. Reproducibility

- Python 3.14.4, `pipecat-ai` 1.18.0, `onnxruntime` 1.32.0, Windows 11. CI chạy Python 3.12 trên Ubuntu.
- Cài đặt: `python -m pip install -e ".[dev,piper]"`, chép `.env.example` thành `.env`, điền `GROQ_API_KEY`.
- Lần chạy đầu, Piper tải file giọng 63 MB về `~/.cache/pipecat/piper`, nên phiên đầu tiên khởi động chậm.
- Chạy: `voice-agent run` rồi mở <http://localhost:7860/client>.
- Kiểm tra offline: `ruff check .`, `pytest -q`, `voice-agent eval`.
- Đo latency: `eval/voice_sim.py`, không qua mic/loa và trình duyệt, nên chưa gồm độ trễ WebRTC.

## 7. Phần nâng cao

**C. Đo latency tự động.** `latency.py` dùng `UserBotLatencyObserver` có sẵn của Pipecat thay vì viết lại
phép đo. Observer lấy mốc từ `VADUserStoppedSpeakingFrame` trừ `stop_secs`; nếu dùng
`UserStoppedSpeakingFrame` như gợi ý của đề thì thời gian chờ VAD bị bỏ sót, mà đó chính là thứ cần
tuning. Câu chào không được tính. `voice-agent latency` in trung bình, p90 và từng chặng;
`--turns` in bảng Markdown cho `docs/EVALUATION.md`.

**D. Xử lý im lặng.** `idle.py` giữ logic đếm, `bot.py` nối vào `on_user_turn_idle`. Bật bằng
`USER_IDLE_SECS` (0 = tắt). Lời chào được xếp trước `EndFrame` nên bot nói xong mới đóng phiên.
