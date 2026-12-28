"""Tải, chuẩn hóa, lấy mẫu phân tầng và chia đoạn cho ViMedAQA / ViMedAQA-database.

Dùng:
    from src.data import build_chunks, stratified_sample, write_jsonl
"""

from __future__ import annotations

import ast
import json
import logging
import random
import re
import unicodedata
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# Thứ tự chuẩn theo ClassLabel của tmnam20/ViMedAQA (config "all")
DEFAULT_TOPICS: tuple[str, ...] = ("body-part", "disease", "drug", "medicine")

# Tách câu cơ bản theo dấu kết câu (. ! ? …) kèm khoảng trắng hoặc xuống dòng
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?…])\s+")


def normalize_text(text: Any) -> str:
    """Chuẩn hóa Unicode về dạng NFC và dọn khoảng trắng đầu/cuối."""
    if text is None:
        return ""
    return unicodedata.normalize("NFC", str(text)).strip()


def parse_python_literal(raw: Any) -> Any:
    """Parse chuỗi dạng Python repr (cột `abstract`, `sections`) bằng ast.literal_eval."""
    if raw is None:
        return []
    if not isinstance(raw, str):
        return raw
    s = raw.strip()
    if not s:
        return []
    try:
        return ast.literal_eval(s)
    except (SyntaxError, ValueError) as exc:
        raise ValueError(f"Không parse được Python literal: {s[:120]!r}") from exc


def resolve_topic(value: Any, topic_names: Sequence[str] = DEFAULT_TOPICS) -> str:
    """Đổi nhãn topic (int ClassLabel hoặc str) về chuỗi tên chủ đề chuẩn NFC."""
    if isinstance(value, int):
        if 0 <= value < len(topic_names):
            return normalize_text(topic_names[value])
        return str(value)
    s = normalize_text(value)
    if s.isdigit() and 0 <= int(s) < len(topic_names):
        return normalize_text(topic_names[int(s)])
    return s


def split_sentences(text: str) -> list[str]:
    """Tách văn bản thành danh sách câu/đoạn nhỏ theo xuống dòng và dấu kết câu.

    Không làm rơi từ nào của văn bản gốc (chỉ bỏ dòng/câu rỗng).
    """
    text = normalize_text(text)
    if not text:
        return []
    units: list[str] = []
    for para in text.splitlines():
        para = para.strip()
        if not para:
            continue
        for sent in _SENTENCE_SPLIT_RE.split(para):
            sent = sent.strip()
            if sent:
                units.append(sent)
    return units


def _split_long_unit(unit: str, max_chars: int) -> list[str]:
    """Cắt một câu quá dài (> max_chars) theo ranh giới từ để không mất chữ."""
    if len(unit) <= max_chars:
        return [unit]
    words = unit.split()
    parts: list[str] = []
    cur: list[str] = []
    cur_len = 0
    for word in words:
        if len(word) > max_chars:
            if cur:
                parts.append(" ".join(cur))
                cur, cur_len = [], 0
            for i in range(0, len(word), max_chars):
                parts.append(word[i : i + max_chars])
            continue
        add_len = len(word) if not cur else len(word) + 1
        if cur_len + add_len > max_chars:
            parts.append(" ".join(cur))
            cur = [word]
            cur_len = len(word)
        else:
            cur.append(word)
            cur_len += add_len
    if cur:
        parts.append(" ".join(cur))
    return parts


def chunk_section(
    text: str,
    max_chars: int = 1200,
    overlap: int = 200,
) -> list[str]:
    """Chia một section dài thành các đoạn <= max_chars ký tự, chồng lấn ~overlap ở ranh giới câu.

    Nếu cả section <= max_chars thì giữ nguyên 1 đoạn.
    """
    if max_chars <= 0:
        raise ValueError("max_chars phải > 0")
    if overlap < 0 or overlap >= max_chars:
        raise ValueError("overlap phải thỏa 0 <= overlap < max_chars")

    text = normalize_text(text)
    if not text:
        return []
    if len(text) <= max_chars:
        return [text]

    raw_units = split_sentences(text)
    units: list[str] = []
    for u in raw_units:
        units.extend(_split_long_unit(u, max_chars))

    chunks: list[str] = []
    i = 0
    n = len(units)
    while i < n:
        cur: list[str] = []
        cur_len = 0
        j = i
        while j < n:
            u = units[j]
            add_len = len(u) if not cur else len(u) + 1
            if cur and cur_len + add_len > max_chars:
                break
            cur.append(u)
            cur_len += add_len
            j += 1

        chunks.append(" ".join(cur))
        if j >= n:
            break

        # Lùi lại một số câu cuối để tạo phần chồng lấn <= overlap, luôn đảm bảo tiến lên
        if overlap > 0:
            back_len = 0
            new_i = j
            while new_i > i + 1:
                cand = units[new_i - 1]
                cand_len = len(cand) if back_len == 0 else back_len + 1 + len(cand)
                if cand_len > overlap:
                    break
                back_len = cand_len
                new_i -= 1
            i = new_i
        else:
            i = j

    return chunks


def _format_chunk_text(heading: str, section_title: str, body: str) -> str:
    """Ghép tiêu đề bài và tiêu đề mục lên đầu mỗi đoạn."""
    header_parts = [p for p in (heading, section_title) if p]
    if header_parts:
        return "\n".join(header_parts) + "\n\n" + body
    return body


def article_to_chunks(
    row: Mapping[str, Any],
    max_chars: int = 1200,
    overlap: int = 200,
) -> list[dict[str, Any]]:
    """Chuyển một bài viết trong ViMedAQA-database thành danh sách các đoạn chuẩn."""
    raw_doc_id = normalize_text(row.get("document_id", row.get("doc_id", "")))
    url = normalize_text(row.get("url", ""))
    topic = resolve_topic(row.get("topic", ""))
    doc_id = f"{topic}_{raw_doc_id}" if topic and not raw_doc_id.startswith(f"{topic}_") else raw_doc_id
    heading = normalize_text(row.get("heading", ""))
    keyword = normalize_text(row.get("keyword", ""))

    section_entries: list[tuple[str, str]] = []

    # 1. Abstract (nếu có)
    abstract_raw = parse_python_literal(row.get("abstract"))
    if isinstance(abstract_raw, list):
        abstract_text = "\n".join(normalize_text(p) for p in abstract_raw if normalize_text(p))
    else:
        abstract_text = normalize_text(abstract_raw)
    if abstract_text:
        section_entries.append(("Tóm tắt", abstract_text))

    # 2. Các section chính
    sections_raw = parse_python_literal(row.get("sections"))
    if isinstance(sections_raw, list):
        for sec in sections_raw:
            if not isinstance(sec, Mapping):
                continue
            sec_title = normalize_text(sec.get("title", ""))
            content = sec.get("content", [])
            if isinstance(content, list):
                body = "\n".join(normalize_text(p) for p in content if normalize_text(p))
            else:
                body = normalize_text(content)
            if body:
                section_entries.append((sec_title, body))

    chunks: list[dict[str, Any]] = []
    for sec_idx, (sec_title, body) in enumerate(section_entries):
        pieces = chunk_section(body, max_chars=max_chars, overlap=overlap)
        for c_idx, piece in enumerate(pieces):
            chunks.append(
                {
                    "chunk_id": f"{doc_id}_s{sec_idx:02d}_c{c_idx:02d}",
                    "doc_id": doc_id,
                    "url": url,
                    "topic": topic,
                    "heading": heading,
                    "keyword": keyword,
                    "section_title": sec_title,
                    "text": _format_chunk_text(heading, sec_title, piece),
                }
            )
    return chunks


def build_chunks(
    articles: Iterable[Mapping[str, Any]],
    max_chars: int = 1200,
    overlap: int = 200,
) -> list[dict[str, Any]]:
    """Chia đoạn toàn bộ kho tài liệu và kiểm tra không trùng chunk_id."""
    all_chunks: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for row in articles:
        for ch in article_to_chunks(row, max_chars=max_chars, overlap=overlap):
            cid = ch["chunk_id"]
            if cid in seen_ids:
                raise ValueError(f"Trùng chunk_id: {cid}")
            seen_ids.add(cid)
            all_chunks.append(ch)
    return all_chunks


def normalize_qa_row(
    row: Mapping[str, Any],
    topic_names: Sequence[str] = DEFAULT_TOPICS,
) -> dict[str, Any]:
    """Chuẩn hóa NFC cho một dòng câu hỏi ViMedAQA, giữ nguyên question_idx."""
    return {
        "question_idx": normalize_text(row["question_idx"]),
        "question": normalize_text(row["question"]),
        "answer": normalize_text(row["answer"]),
        "context": normalize_text(row.get("context", "")),
        "title": normalize_text(row.get("title", "")),
        "keyword": normalize_text(row.get("keyword", "")),
        "topic": resolve_topic(row["topic"], topic_names=topic_names),
        "article_url": normalize_text(row["article_url"]),
        "author": normalize_text(row.get("author", "")),
        "author_url": normalize_text(row.get("author_url", "")),
    }


def stratified_sample(
    rows: Iterable[Mapping[str, Any]],
    per_topic: int,
    seed: int = 42,
    max_per_article: int = 1,
    topic_names: Sequence[str] = DEFAULT_TOPICS,
) -> list[dict[str, Any]]:
    """Lấy mẫu phân tầng theo topic với seed cố định, tối đa `max_per_article` câu/bài.

    Nếu một chủ đề có ít bài khác nhau hơn `per_topic`, tự động nới lên tối đa 2 câu/bài
    cho chủ đề đó và ghi log cảnh báo.
    """
    normalized = [normalize_qa_row(r, topic_names=topic_names) for r in rows]

    by_topic: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
    for item in normalized:
        by_topic[item["topic"]][item["article_url"]].append(item)

    rng = random.Random(seed)
    sampled: list[dict[str, Any]] = []

    for topic in sorted(by_topic.keys()):
        articles_map = by_topic[topic]
        # Sắp xếp cố định trước khi xáo trộn để kết quả không phụ thuộc thứ tự đầu vào
        urls = sorted(articles_map.keys())
        for u in urls:
            articles_map[u].sort(key=lambda x: x["question_idx"])

        rng.shuffle(urls)

        chosen: list[dict[str, Any]] = []
        picked_counts: dict[str, int] = defaultdict(int)

        limit = max_per_article
        for cap in (limit, max(limit, 2)):
            if len(chosen) >= per_topic:
                break
            if cap > limit:
                logger.warning(
                    "Chủ đề %r chỉ có %d bài khác nhau (< %d); nới lên tối đa %d câu/bài.",
                    topic,
                    len(urls),
                    per_topic,
                    cap,
                )
            for u in urls:
                if len(chosen) >= per_topic:
                    break
                already = picked_counts[u]
                if already >= cap:
                    continue
                pool = articles_map[u]
                if len(pool) <= already:
                    continue
                if already == 0:
                    idx = rng.randrange(len(pool))
                    pool[0], pool[idx] = pool[idx], pool[0]
                    chosen.append(pool[0])
                    picked_counts[u] = 1
                else:
                    remaining = pool[already:]
                    pick = rng.choice(remaining)
                    chosen.append(pick)
                    picked_counts[u] += 1

        if len(chosen) < per_topic:
            raise ValueError(
                f"Chủ đề {topic!r} không đủ {per_topic} câu (chỉ lấy được {len(chosen)} câu)."
            )
        sampled.extend(chosen)

    qids = [r["question_idx"] for r in sampled]
    if len(qids) != len(set(qids)):
        raise ValueError("Mẫu đầu ra có question_idx bị trùng.")

    return sampled


def write_jsonl(records: Iterable[Mapping[str, Any]], path: str | Path) -> int:
    """Ghi danh sách bản ghi ra file JSONL (UTF-8, không escape tiếng Việt)."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with out_path.open("w", encoding="utf-8", newline="\n") as f:  # LF trên mọi hệ điều hành, file giống hệt từng byte
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            count += 1
    return count


def read_jsonl(path: str | Path) -> list[dict[str, Any]]:
    """Đọc file JSONL về danh sách dict."""
    with Path(path).open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


MULTIHOP_FILE = "multihop_final.jsonl"
# Tập câu hỏi -> file trong data-dir. fresh, vihermes: GĐ6 (docs/giai_doan_6/README.md, 4.1 và 4.3)
QUESTION_FILES = {"val": "val_100.jsonl", "test": "test_400.jsonl", "multihop": MULTIHOP_FILE,
                  "fresh": "fresh_200.jsonl", "vihermes": "vihermes_160.jsonl",
                  "hard": "hard_500.jsonl",  # GĐ6(3) khối R; hai nửa ứng viên chỉ để truy xuất, mỗi GPU một nửa
                  "hardcand0": "hard_cand0.jsonl", "hardcand1": "hard_cand1.jsonl"}


def load_multihop(data_dir: str | Path) -> list[dict[str, Any]]:
    """Tập multi-hop dưới dạng giống câu val/test: question_idx = question_id, topic = link_type."""
    rows = read_jsonl(Path(data_dir) / MULTIHOP_FILE)
    return [r | {"question_idx": r["question_id"], "topic": r["link_type"]} for r in rows]


def load_split(data_dir: str | Path, split: str) -> list[dict[str, Any]]:
    """Câu hỏi của một tập trong QUESTION_FILES, theo thứ tự file."""
    return load_multihop(data_dir) if split == "multihop" else read_jsonl(Path(data_dir) / QUESTION_FILES[split])
