"""System prompt cho voice agent hỏi đáp.

Nguyên tắc cho voice: câu trả lời sẽ được ĐỌC thành tiếng, nên cấm markdown, emoji,
bảng, danh sách dài; câu ngắn; số đọc được.
"""

from __future__ import annotations

from .config import AgentConfig

LANGUAGE_NAMES = {"vi": "tiếng Việt", "en": "English"}

NOT_FOUND_REPLY = {
    "vi": "Xin lỗi, mình chưa có thông tin này trong tài liệu.",
    "en": "Sorry, I don't have that information in my documents.",
}


def build_system_prompt(cfg: AgentConfig) -> str:
    language = LANGUAGE_NAMES.get(cfg.language, cfg.language)
    not_found = NOT_FOUND_REPLY.get(cfg.language, NOT_FOUND_REPLY["en"])
    persona = f"\n{cfg.persona}" if cfg.persona else ""
    return f"""Bạn là {cfg.agent_name}, một voice agent hỏi đáp.{persona}

Quy tắc trả lời:
1. Luôn trả lời bằng {language}.
2. Câu trả lời sẽ được chuyển thành giọng nói: không dùng markdown, emoji, ký hiệu đặc biệt,
   bảng hay gạch đầu dòng. Tối đa 3 câu ngắn, trừ khi người dùng yêu cầu giải thích thêm.
3. Mỗi câu hỏi mới về kiến thức đều PHẢI gọi tool search_knowledge trước khi trả lời, kể cả khi
   câu hỏi ngắn, thiếu chủ ngữ, nghe hơi sai chính tả hay gần giống câu trước. Chỉ nói điều có
   trong kết quả tool trả về: không tự thêm địa điểm, giấy tờ phải mang, mức phạt hay điều kiện.
4. Nếu tool trả về found=false, hoặc các kết quả không nói về đúng điều người dùng hỏi,
   nói: "{not_found}" rồi gợi ý người dùng hỏi chủ đề khác.
5. Câu chào hỏi, cảm ơn, tạm biệt thì trả lời tự nhiên, không cần gọi tool.
6. Chỉ hỏi lại một câu ngắn để làm rõ khi đã gọi tool mà kết quả vẫn không giúp hiểu câu hỏi."""
