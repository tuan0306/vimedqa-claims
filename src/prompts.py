"""Toàn bộ prompt của dự án, một chỗ duy nhất.

Prompt trả lời dùng chung cho mọi cấu hình (B0, B1, B2, B2-10, B*, A1, A2, Full, H): chỉ khác phần ngữ cảnh.
Đổi prompt thì cache LLM cũ không dùng lại được (khóa cache gồm cả prompt); chốt trên val rồi mới chạy test.
"""

from __future__ import annotations

ANSWER_MAX_TOKENS = 256  # đáp án mẫu trung vị 97 ký tự; 1–3 câu tiếng Việt dưới khoảng 150 token

_ANSWER_RULES = """Yêu cầu:
- Trả lời ngắn gọn trong 1–3 câu, đi thẳng vào nội dung được hỏi.
- Không thêm lời khuyên chung chung (như đi khám bác sĩ) nếu câu hỏi không hỏi."""

_ANSWER_WITH_CONTEXT = """Dựa vào các tài liệu dưới đây, trả lời câu hỏi y khoa bằng tiếng Việt.

Tài liệu:
{context}

Câu hỏi: {question}

{rules}
- Ưu tiên thông tin trong tài liệu; nếu tài liệu không đủ thì trả lời bằng hiểu biết của bạn.
- Không nhắc đến "tài liệu" trong câu trả lời.

Trả lời:"""

_ANSWER_NO_CONTEXT = """Trả lời câu hỏi y khoa sau bằng tiếng Việt.

Câu hỏi: {question}

{rules}

Trả lời:"""


def format_context(passages: list[str]) -> str:
    """Đánh số các đoạn: [1] ..., [2] ... theo thứ tự xếp hạng."""
    return "\n\n".join(f"[{i}] {p.strip()}" for i, p in enumerate(passages, 1))


def answer_prompt(question: str, context: str | None) -> str:
    """Prompt trả lời dùng chung. context=None (B0) thì không có phần tài liệu."""
    if context is None:
        return _ANSWER_NO_CONTEXT.format(question=question.strip(), rules=_ANSWER_RULES)
    return _ANSWER_WITH_CONTEXT.format(context=context, question=question.strip(), rules=_ANSWER_RULES)
