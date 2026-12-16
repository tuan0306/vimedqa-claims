"""Đọc đầu ra LLM cho pipeline CLAIMS và tách phần thân đoạn.

Chỉ dùng thư viện chuẩn (`re`) và không import `src.prompts`.
"""

from __future__ import annotations

import re

# Chấp nhận khoảng trắng, gạch đầu dòng (-, –, —, •, +, hoặc * kèm khoảng trắng),
# đánh số đầu dòng (1., 1)), và dấu in đậm/nghiêng markdown quanh nhãn hoặc quanh cả dòng.
_BULLET = r"(?:[-–—•+]\s*|\*\s+)?(?:\d+[.)]\s+)?"
_OPEN = r"(?P<open>\*{1,3})?"
_INLINE_NUM = r"(?:\d+[.)]\s+)?"
# Chỉ khớp dấu đóng markdown sau ':' khi thực sự có dấu mở ở đầu nhãn (tránh nuốt '**' của giá trị).
_LABEL_SEP = (
    r"(?(open)"
    r"(?:(?P=open)\s*[:：]\s*|[:：](?P=open)\s*|[:：]\s+(?P=open)(?:\s+|$)|(?P<unclosed>[:：])\s*)"
    r"|[:：]\s*)"
)

_CLAIM_RE = re.compile(
    rf"^\s*{_BULLET}{_OPEN}\s*{_INLINE_NUM}CLAIM\s*{_LABEL_SEP}(?P<val>.*)$",
    re.IGNORECASE,
)
_TRIPLE_FIELD_RE = re.compile(
    rf"^\s*{_BULLET}{_OPEN}\s*{_INLINE_NUM}(?P<key>SUBJECT|PREDICATE|OBJECT)\s*{_LABEL_SEP}(?P<val>.*)$",
    re.IGNORECASE,
)
_ENTITY_RE = re.compile(
    rf"^\s*{_BULLET}{_OPEN}\s*{_INLINE_NUM}ENTITY[_\s-]*(?P<idx>\d+)\s*{_LABEL_SEP}(?P<val>.*)$",
    re.IGNORECASE,
)
_PREDICATE_RE = re.compile(
    rf"^\s*{_BULLET}{_OPEN}\s*{_INLINE_NUM}PREDICATE\s*{_LABEL_SEP}(?P<val>.*)$",
    re.IGNORECASE,
)
_NO_ADDITIONAL_RE = re.compile(r"""^[\s"'`*]*NO_ADDITIONAL_CLAIMS\b""", re.IGNORECASE)


def _strip_line_wrapper(line: str) -> str:
    """Bỏ cặp ngoặc kép hoặc backtick bọc cả dòng nếu có (vd `"PREDICATE: ..."`)."""
    s = line.strip()
    for quote in ('"', "`"):
        if len(s) >= 2 and s.startswith(quote) and s.endswith(quote) and quote not in s[1:-1]:
            return s[1:-1].strip()
    return line


def _extract_value(match: re.Match[str]) -> str:
    """Làm sạch khoảng trắng hai đầu và dấu markdown * / ** / *** bọc thừa quanh giá trị."""
    val = match.group("val").strip()
    open_mark = match.group("open")
    if (
        open_mark
        and match.group("unclosed")
        and val.endswith(open_mark)
        and val.count(open_mark) % 2 == 1
    ):
        val = val[: -len(open_mark)].strip()
    for mark in ("***", "**", "*"):
        k = len(mark)
        if val.startswith(mark) and val.endswith(mark) and len(val) > 2 * k and mark not in val[k:-k]:
            val = val[k:-k].strip()
            break
    if not val.strip("*"):
        return ""
    return val


_QUOTE_PAIRS = ('""', "“”", "''", "``")


def _clean_field(val: str) -> str:
    """Làm sạch một trường triple/thực thể: bỏ ngoặc bọc cả giá trị và dấu câu cuối, để cùng một thực thể
    không thành nhiều nút ("thuốc A" / thuốc A / thuốc A.) trước khi gộp thực thể."""
    val = val.strip().rstrip(".;,").strip()  # dấu chấm có thể nằm ngoài ngoặc: "ho khan".
    for pair in _QUOTE_PAIRS:
        if len(val) >= 2 and val[0] == pair[0] and val[-1] == pair[1] and pair[0] not in val[1:-1]:
            val = val[1:-1].strip()
            break
    return val.rstrip(".;,").strip()


def chunk_body(chunk: dict) -> str:
    """Tách phần thân đoạn, bỏ tiền tố tiêu đề mà `src/data.py::_format_chunk_text` đã ghép."""
    header_parts = [p for p in (chunk["heading"], chunk["section_title"]) if p]
    prefix = ("\n".join(header_parts) + "\n\n") if header_parts else ""
    text = chunk["text"].replace("\r\n", "\n") if "\r\n" in chunk["text"] else chunk["text"]
    assert text.startswith(prefix), (
        f"text của đoạn {chunk.get('chunk_id', '?')!r} không bắt đầu bằng tiền tố heading/section_title"
    )
    return text[len(prefix) :]


def parse_claims(output: str) -> list[str]:
    """Đọc các dòng `CLAIM: <nội dung>`, bỏ dòng khác/rỗng và bỏ trùng hệt (giữ thứ tự xuất hiện)."""
    claims: list[str] = []
    seen: set[str] = set()
    for line in output.splitlines():
        m = _CLAIM_RE.match(_strip_line_wrapper(line))
        if not m:
            continue
        val = _extract_value(m).replace("**", "").strip()  # in đậm giữa câu làm lệch so trùng và vector claim
        if val and val not in seen:
            seen.add(val)
            claims.append(val)
    return claims


def parse_gleaning(output: str) -> list[str]:
    """Đọc đầu ra Prompt 2 (gleaning): giữ các dòng CLAIM (kể cả khi lẫn cờ dừng), chỉ cờ dừng thì `[]`."""
    return [c for c in parse_claims(output) if not _NO_ADDITIONAL_RE.match(c)]


def parse_triple(output: str) -> tuple[str, str, str] | None:
    """Đọc bộ ba `(SUBJECT, PREDICATE, OBJECT)` của triple đầu tiên; thiếu/rỗng thì `None`."""
    fields: dict[str, str] = {}
    for line in output.splitlines():
        m = _TRIPLE_FIELD_RE.match(_strip_line_wrapper(line))
        if not m:
            continue
        key = m.group("key").upper()
        if key in fields:
            break
        fields[key] = _clean_field(_extract_value(m))
    if len(fields) < 3:
        return None
    subj, pred, obj = fields["SUBJECT"], fields["PREDICATE"], fields["OBJECT"]
    if not (subj and pred and obj):
        return None
    return (subj, pred, obj)


def parse_entities(output: str) -> tuple[str, str] | None:
    """Đọc `ENTITY_1`, `ENTITY_2` từ Fallback 6B-1; lấy lần xuất hiện đầu mỗi chỉ số, >2 thì lấy 2 đầu."""
    entities: dict[int, str] = {}
    for line in output.splitlines():
        m = _ENTITY_RE.match(_strip_line_wrapper(line))
        if not m:
            continue
        idx = int(m.group("idx"))
        if idx not in entities:
            entities[idx] = _clean_field(_extract_value(m))
    if len(entities) < 2:
        return None
    first_two = [val for _, val in sorted(entities.items())[:2]]
    if not (first_two[0] and first_two[1]):
        return None
    return (first_two[0], first_two[1])


def parse_relation(output: str) -> str | None:
    """Đọc dòng `PREDICATE:` hợp lệ đầu tiên từ Fallback 6B-2; thiếu hoặc rỗng thì `None`."""
    for line in output.splitlines():
        m = _PREDICATE_RE.match(_strip_line_wrapper(line))
        if not m:
            continue
        val = _clean_field(_extract_value(m))
        if val:
            return val
    return None


def rule_triple(keyword: str) -> tuple[str, str, str]:
    """Luật cuối thay SciSpaCy (Quyết định 4): vòng tự thân ở nút chủ thể của bài."""
    kw = keyword.strip()
    if not kw:
        raise ValueError("keyword không được rỗng")
    return (kw, "liên quan đến", kw)
