"""Đọc đầu ra LLM cho pipeline CLAIMS và tách phần thân đoạn.

Chỉ dùng thư viện chuẩn (`re`) và không import `src.prompts`.
"""

from __future__ import annotations

import re

# Chấp nhận khoảng trắng, gạch đầu dòng (-, •, hoặc * kèm khoảng trắng),
# và dấu in đậm/nghiêng markdown quanh nhãn hoặc quanh cả dòng.
_BULLET = r"(?:[-•]\s*|\*\s+)?"
_OPEN = r"(?P<open>\*{1,2})?"
_LABEL_SEP = (
    r"(?:"
    r"(?P<closed>\*{1,2})\s*:\s*"
    r"|:(?P<closed_imm>\*{1,2})\s*"
    r"|:\s+(?P<closed_sp>\*{1,2})(?:\s+|$)"
    r"|:\s*"
    r")"
)

_CLAIM_RE = re.compile(
    rf"^\s*{_BULLET}{_OPEN}\s*CLAIM\s*{_LABEL_SEP}(?P<val>.*)$",
    re.IGNORECASE,
)
_TRIPLE_FIELD_RE = re.compile(
    rf"^\s*{_BULLET}{_OPEN}\s*(?P<key>SUBJECT|PREDICATE|OBJECT)\s*{_LABEL_SEP}(?P<val>.*)$",
    re.IGNORECASE,
)
_ENTITY_RE = re.compile(
    rf"^\s*{_BULLET}{_OPEN}\s*ENTITY[_\s-]*(?P<idx>\d+)\s*{_LABEL_SEP}(?P<val>.*)$",
    re.IGNORECASE,
)
_PREDICATE_RE = re.compile(
    rf"^\s*{_BULLET}{_OPEN}\s*PREDICATE\s*{_LABEL_SEP}(?P<val>.*)$",
    re.IGNORECASE,
)
_NO_ADDITIONAL_RE = re.compile(r"^NO_ADDITIONAL_CLAIMS\.?$", re.IGNORECASE)


def _extract_value(match: re.Match[str]) -> str:
    """Làm sạch khoảng trắng hai đầu và dấu markdown * / ** bọc thừa quanh giá trị."""
    val = match.group("val").strip()
    open_mark = match.group("open")
    closed_in_label = bool(
        match.group("closed") or match.group("closed_imm") or match.group("closed_sp")
    )
    if open_mark and not closed_in_label and val.endswith(open_mark):
        candidate = val[: -len(open_mark)]
        if open_mark not in candidate:
            val = candidate.strip()
    if val.startswith("**") and val.endswith("**") and len(val) > 4 and "**" not in val[2:-2]:
        val = val[2:-2].strip()
    return val


def chunk_body(chunk: dict) -> str:
    """Tách phần thân đoạn, bỏ tiền tố `f"{heading}\\n{section_title}\\n\\n"` mà `src/data.py` đã ghép."""
    prefix = f"{chunk['heading']}\n{chunk['section_title']}\n\n"
    text = chunk["text"]
    assert text.startswith(prefix), (
        f"text của đoạn {chunk.get('chunk_id', '?')!r} không bắt đầu bằng tiền tố heading/section_title"
    )
    return text[len(prefix) :]


def parse_claims(output: str) -> list[str]:
    """Đọc các dòng `CLAIM: <nội dung>`, bỏ dòng khác/rỗng và bỏ trùng hệt (giữ thứ tự xuất hiện)."""
    claims: list[str] = []
    seen: set[str] = set()
    for line in output.splitlines():
        m = _CLAIM_RE.match(line)
        if not m:
            continue
        val = _extract_value(m)
        if val and val not in seen:
            seen.add(val)
            claims.append(val)
    return claims


def parse_gleaning(output: str) -> list[str]:
    """Đọc đầu ra Prompt 2 (gleaning): giữ các dòng CLAIM (kể cả khi lẫn cờ dừng), chỉ cờ dừng thì `[]`."""
    return [c for c in parse_claims(output) if not _NO_ADDITIONAL_RE.match(c)]


def parse_triple(output: str) -> tuple[str, str, str] | None:
    """Đọc bộ ba `(SUBJECT, PREDICATE, OBJECT)` lấy lần xuất hiện đầu tiên mỗi trường; thiếu/rỗng thì `None`."""
    fields: dict[str, str] = {}
    for line in output.splitlines():
        m = _TRIPLE_FIELD_RE.match(line)
        if not m:
            continue
        key = m.group("key").upper()
        if key not in fields:
            fields[key] = _extract_value(m)
    if len(fields) < 3:
        return None
    subj, pred, obj = fields["SUBJECT"], fields["PREDICATE"], fields["OBJECT"]
    if not (subj and pred and obj):
        return None
    return (subj, pred, obj)


def parse_entities(output: str) -> tuple[str, str] | None:
    """Đọc `ENTITY_1`, `ENTITY_2` từ Fallback 6B-1; nhiều hơn 2 thì lấy 2 đầu, thiếu/rỗng thì `None`."""
    entities: dict[int, str] = {}
    for line in output.splitlines():
        m = _ENTITY_RE.match(line)
        if not m:
            continue
        idx = int(m.group("idx"))
        if idx not in entities:
            entities[idx] = _extract_value(m)
    if len(entities) < 2:
        return None
    first_two = [val for _, val in sorted(entities.items())[:2]]
    if not (first_two[0] and first_two[1]):
        return None
    return (first_two[0], first_two[1])


def parse_relation(output: str) -> str | None:
    """Đọc dòng `PREDICATE:` đầu tiên từ Fallback 6B-2; thiếu hoặc rỗng thì `None`."""
    for line in output.splitlines():
        m = _PREDICATE_RE.match(line)
        if m:
            return _extract_value(m) or None
    return None


def rule_triple(keyword: str) -> tuple[str, str, str]:
    """Luật cuối thay SciSpaCy (Quyết định 4): vòng tự thân ở nút chủ thể của bài."""
    kw = keyword.strip()
    if not kw:
        raise ValueError("keyword không được rỗng")
    return (kw, "liên quan đến", kw)
