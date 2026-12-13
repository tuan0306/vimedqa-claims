"""Chọn cặp bài liên kết cho tập câu hỏi multi-hop (Bước 8 / P7, không dùng LLM).

Chạy:
    python -m scripts.pair_articles
    python -m scripts.pair_articles --chunks data/chunks.jsonl --out data/multihop_pairs.jsonl --target 350 --seed 42
    python -m scripts.pair_articles --inspect 20
"""

from __future__ import annotations

import argparse
import logging
import random
import re
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

from src.data import normalize_text, read_jsonl, write_jsonl

logger = logging.getLogger(__name__)

# 3 loại liên kết bắt buộc (khoảng 1/3 mỗi loại)
LINK_TYPES: tuple[tuple[str, str, str], ...] = (
    ("drug-disease", "drug", "disease"),
    ("disease-body-part", "disease", "body-part"),
    ("medicine-disease", "medicine", "disease"),
)

# Bài bệnh hay nhắc thoáng qua tên bộ phận ("huyết khối tĩnh mạch", "chụp động mạch vành"), nên loại này
# chỉ nhận cặp mà bài cầu nối cũng nhắc lại thực thể của bài kia (đọc mẫu 10 cặp ngày 13/12: 3/10 liên quan thật
# nếu không lọc, 9/10 nếu lọc).
MUTUAL_LINK_TYPES = frozenset({"disease-body-part"})

_WS_RE = re.compile(r"\s+")
_WORD_RE = re.compile(r"\w+", flags=re.UNICODE)

# Loại các dòng chèn link quảng bá bài khác trong thân bài YouMed (vd: "Xem thêm: ...", ">> ...")
# khi dò thực thể cầu nối để tránh ghép nhầm hai bài không liên quan y khoa.
_PROMO_CALLOUT_RE = re.compile(
    r"(?:>>+\s*[^\n.!?]{0,160}[.!?]?)"
    r"|(?:(?<!\w)(?:xem thêm|đọc thêm|tham khảo thêm|tìm hiểu thêm|tìm hiểu ngay|bài viết liên quan|có thể bạn quan tâm)"
    r"(?:\s+bài\s+viết)?\s*(?:[:：]|về\s)[^\n.!?]{0,160}[.!?]?)",
    flags=re.UNICODE | re.IGNORECASE,
)

# Các mục mở đầu / kết bài chung chung, chỉ dùng làm phương án dự phòng nếu mục nội dung chính không khớp
_BOILERPLATE_SECTIONS = frozenset(
    {"tóm tắt", "kết luận", "lời kết", "tài liệu tham khảo", "nguồn tham khảo"}
)


def _norm_lower(text: str) -> str:
    return _WS_RE.sub(" ", normalize_text(text)).strip().lower()


def strip_promo_callouts(text: str) -> str:
    """Loại bỏ các dòng 'Xem thêm: ...' / '>> ...' khi đối sánh thực thể (dùng dấu ngăn ' | ' để không nối từ hai phía)."""
    return _PROMO_CALLOUT_RE.sub(" | ", normalize_text(text))


def count_syllables(text: str) -> int:
    """Đếm số âm tiết (token từ, bỏ dấu câu) của keyword tiếng Việt."""
    return len(_WORD_RE.findall(_norm_lower(text)))


def is_valid_keyword(keyword: str, min_syllables: int = 2) -> bool:
    """Chỉ giữ keyword thực thể có >= min_syllables âm tiết và không phải tiêu đề câu hỏi/bài lỗi scrape."""
    norm = normalize_text(keyword)
    if not norm or any(ch in norm for ch in "?:"):
        return False
    return count_syllables(norm) >= min_syllables


def compile_keyword_pattern(keyword: str) -> re.Pattern[str]:
    """Biên dịch regex khớp keyword theo ranh giới từ, giữ dấu tiếng Việt, không phân biệt hoa/thường."""
    kw = _norm_lower(keyword)
    if not kw or not _WORD_RE.search(kw):
        raise ValueError("Keyword rỗng")
    escaped = r"\s+".join(re.escape(part) for part in kw.split())
    return re.compile(rf"(?<!\w){escaped}(?!\w)", flags=re.UNICODE | re.IGNORECASE)


def keyword_matches(text: str, pattern: re.Pattern[str]) -> bool:
    """Kiểm tra keyword có xuất hiện trong văn bản (chuẩn NFC, giữ dấu, đúng ranh giới từ, bỏ dòng 'Xem thêm')."""
    return pattern.search(strip_promo_callouts(text)) is not None


def _chunk_body(chunk: Mapping[str, Any]) -> str:
    """Lấy phần thân đoạn (bỏ header heading/section_title nếu có)."""
    text = normalize_text(chunk.get("text", ""))
    parts = text.split("\n\n", 1)
    return parts[1] if len(parts) == 2 else text


def _chunk_section_norm(chunk: Mapping[str, Any]) -> str:
    """Lấy tên mục đã chuẩn hóa chữ thường của đoạn."""
    sec = normalize_text(chunk.get("section_title", ""))
    if sec:
        return _norm_lower(sec)
    text = normalize_text(chunk.get("text", ""))
    parts = text.split("\n\n", 1)
    if len(parts) == 2:
        header_lines = parts[0].splitlines()
        if len(header_lines) >= 2:
            return _norm_lower(header_lines[1])
    return ""


def _token_set(text: str) -> set[str]:
    return set(_WORD_RE.findall(_norm_lower(text)))


def _casefold_tokens(text: str) -> set[str]:
    return set(_WORD_RE.findall(normalize_text(text).casefold()))


def jaccard_similarity(tokens_a: set[str], tokens_b: set[str]) -> float:
    """Độ tương đồng Jaccard giữa 2 tập từ."""
    if not tokens_a or not tokens_b:
        return 0.0
    inter = len(tokens_a & tokens_b)
    union = len(tokens_a | tokens_b)
    return inter / union if union else 0.0


def is_duplicate_article(
    art_a: Mapping[str, Any],
    art_b: Mapping[str, Any],
    jaccard_threshold: float = 0.6,
) -> bool:
    """Phát hiện 2 bài trùng ID, trùng URL, trùng tiêu đề/keyword hoặc trùng nội dung."""
    if art_a["doc_id"] == art_b["doc_id"]:
        return True
    if art_a["url"] and art_a["url"] == art_b["url"]:
        return True
    if art_a["heading_norm"] and art_a["heading_norm"] == art_b["heading_norm"]:
        return True
    if art_a["keyword_norm"] and art_a["keyword_norm"] == art_b["keyword_norm"]:
        return True
    return jaccard_similarity(art_a["tokens"], art_b["tokens"]) >= jaccard_threshold


def keywords_overlap_phrase(art_a: Mapping[str, Any], art_b: Mapping[str, Any]) -> bool:
    """Kiểm tra keyword của một bài có nằm trọn (theo ranh giới từ) trong keyword bài kia không.

    Loại các cặp như ('Đứt dây chằng đầu gối', 'Đầu gối') để khi sinh câu hỏi nêu thực thể không phải
    cầu nối thì không vô tình nêu luôn thực thể cầu nối (làm BM25 lấy ngay cả hai bài).
    """
    kw_a = art_a.get("keyword", "")
    kw_b = art_b.get("keyword", "")
    if not _WORD_RE.search(kw_a) or not _WORD_RE.search(kw_b):
        return False
    pat_a = art_a.get("_kw_any_pattern") or compile_keyword_pattern(kw_a)
    pat_b = art_b.get("_kw_any_pattern") or compile_keyword_pattern(kw_b)
    return pat_a.search(normalize_text(kw_b)) is not None or pat_b.search(normalize_text(kw_a)) is not None


def bridge_leaks(bridge_art: Mapping[str, Any], other_art: Mapping[str, Any], bridge_chunk: Mapping[str, Any]) -> bool:
    """Câu hỏi chỉ nêu thực thể của bài kia; nếu tên đó đã kéo được đoạn của bài cầu nối thì BM25 lấy cả hai bài ngay.

    Lộ khi: mọi âm tiết của cầu nối nằm trong keyword bài kia (vd 'Thùy thái dương' và
    'Sa sút trí tuệ thùy trán - thái dương'), hoặc keyword bài kia xuất hiện trong đoạn cầu nối đã chọn.
    """
    if _token_set(bridge_art["keyword"]) <= _token_set(other_art["keyword"]):
        return True
    pat = other_art.get("_kw_any_pattern")
    return pat is not None and pat.search(strip_promo_callouts(_chunk_body(bridge_chunk))) is not None


def mentions_back(bridge_art: Mapping[str, Any], other_art: Mapping[str, Any]) -> bool:
    """Bài cầu nối có nhắc lại keyword của bài kia không (liên kết hai chiều)."""
    pat = other_art.get("_kw_any_pattern")
    body = bridge_art.get("clean_full_body", strip_promo_callouts(bridge_art["full_body"]))
    return pat is not None and pat.search(body) is not None


def group_chunks_by_article(chunks: Iterable[Mapping[str, Any]]) -> dict[str, dict[str, Any]]:
    """Gom các đoạn theo `doc_id` để tạo bản ghi mức bài viết."""
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for ch in chunks:
        grouped[normalize_text(ch["doc_id"])].append(dict(ch))

    articles: dict[str, dict[str, Any]] = {}
    for doc_id, doc_chunks in grouped.items():
        doc_chunks.sort(key=lambda c: normalize_text(c.get("chunk_id", "")))
        first = doc_chunks[0]
        heading = normalize_text(first.get("heading", ""))
        keyword = normalize_text(first.get("keyword", ""))
        if not heading and first.get("text"):
            heading = normalize_text(first["text"].splitlines()[0])
        bodies = [_chunk_body(c) for c in doc_chunks]
        clean_bodies = [strip_promo_callouts(b) for b in bodies]
        full_body = "\n".join(bodies)
        clean_full_body = "\n".join(clean_bodies)
        full_tokens = _token_set(full_body)
        kw_any_pat = compile_keyword_pattern(keyword) if _WORD_RE.search(keyword) else None
        articles[doc_id] = {
            "doc_id": doc_id,
            "url": normalize_text(first.get("url", "")),
            "topic": normalize_text(first.get("topic", "")),
            "heading": heading,
            "heading_norm": _norm_lower(heading),
            "keyword": keyword,
            "keyword_norm": _norm_lower(keyword),
            "_kw_any_pattern": kw_any_pat,
            "chunks": doc_chunks,
            "bodies": bodies,
            "clean_bodies": clean_bodies,
            "full_body": full_body,
            "clean_full_body": clean_full_body,
            "tokens": full_tokens,
            "match_cf_tokens": _casefold_tokens(clean_full_body),
        }
    return articles


def _pick_best_chunk(
    article: Mapping[str, Any],
    pattern: re.Pattern[str],
    min_body_chars: int = 120,
) -> dict[str, Any] | None:
    """Chọn đoạn phù hợp nhất của bài có chứa thực thể cầu nối trong phần thân đoạn (đã lọc dòng 'Xem thêm')."""
    clean_bodies = article.get("clean_bodies")
    if clean_bodies is None:
        clean_bodies = [strip_promo_callouts(b) for b in article["bodies"]]

    candidates: list[tuple[int, int, int, int, str, dict[str, Any]]] = []
    for chunk, clean_body in zip(article["chunks"], clean_bodies):
        matches = list(pattern.finditer(clean_body))
        if not matches:
            continue
        body_len = len(clean_body)
        long_enough = 1 if body_len >= min_body_chars else 0
        is_substantive = 0 if _chunk_section_norm(chunk) in _BOILERPLATE_SECTIONS else 1
        capped_matches = min(len(matches), 3)
        ideal_dist = -abs(body_len - 700)
        candidates.append(
            (-long_enough, -is_substantive, -capped_matches, -ideal_dist, chunk["chunk_id"], chunk)
        )
    if not candidates:
        return None
    candidates.sort(key=lambda x: (x[0], x[1], x[2], x[3], x[4]))
    return candidates[0][5]


def _build_inverted_index(arts: Sequence[dict[str, Any]]) -> dict[str, list[int]]:
    """Tạo chỉ mục ngược token -> danh sách vị trí bài để lọc nhanh trước khi chạy regex."""
    inv: dict[str, list[int]] = defaultdict(list)
    for idx, art in enumerate(arts):
        cf_tokens = art.get("match_cf_tokens")
        if cf_tokens is None:
            cf_tokens = _casefold_tokens(art.get("clean_full_body", art["full_body"]))
        for tok in cf_tokens:
            inv[tok].append(idx)
    return inv


def _candidate_article_indices(
    kw_cf_tokens: Sequence[str],
    inv_index: Mapping[str, list[int]],
    arts: Sequence[dict[str, Any]],
) -> list[int]:
    """Lấy danh sách chỉ số bài chứa đầy đủ các token của keyword, giữ nguyên thứ tự `arts`."""
    if not kw_cf_tokens:
        return []
    rarest_tok = min(kw_cf_tokens, key=lambda t: len(inv_index.get(t, ())))
    postings = inv_index.get(rarest_tok, [])
    if not postings:
        return []
    out: list[int] = []
    for idx in postings:
        cf_tokens = arts[idx].get("match_cf_tokens")
        if cf_tokens is None or all(t in cf_tokens for t in kw_cf_tokens):
            out.append(idx)
    return out


def find_candidate_pairs(
    articles: Mapping[str, dict[str, Any]],
    min_syllables: int = 2,
    jaccard_threshold: float = 0.6,
    min_body_chars: int = 120,
) -> dict[str, list[dict[str, Any]]]:
    """Tìm toàn bộ cặp bài ứng viên cho 3 loại liên kết theo keyword khớp ranh giới từ."""
    by_topic: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for art in articles.values():
        by_topic[art["topic"]].append(art)
    for topic in by_topic:
        by_topic[topic].sort(key=lambda a: a["doc_id"])

    patterns: dict[str, re.Pattern[str]] = {}
    kw_tokens_map: dict[str, tuple[str, ...]] = {}
    for doc_id, art in articles.items():
        if is_valid_keyword(art["keyword"], min_syllables=min_syllables):
            patterns[doc_id] = compile_keyword_pattern(art["keyword"])
            kw_tokens_map[doc_id] = tuple(sorted(_casefold_tokens(art["keyword"])))

    inv_by_topic = {topic: _build_inverted_index(arts) for topic, arts in by_topic.items()}
    candidates_by_link: dict[str, list[dict[str, Any]]] = {lt[0]: [] for lt in LINK_TYPES}

    for link_type, topic_a, topic_b in LINK_TYPES:
        arts_a = by_topic.get(topic_a, [])
        arts_b = by_topic.get(topic_b, [])
        inv_a = inv_by_topic.get(topic_a, {})
        inv_b = inv_by_topic.get(topic_b, {})

        self_chunk_a = {
            a["doc_id"]: _pick_best_chunk(a, patterns[a["doc_id"]], min_body_chars=min_body_chars)
            for a in arts_a
            if a["doc_id"] in patterns
        }
        self_chunk_b = {
            b["doc_id"]: _pick_best_chunk(b, patterns[b["doc_id"]], min_body_chars=min_body_chars)
            for b in arts_b
            if b["doc_id"] in patterns
        }

        seen_pair_keys: set[tuple[str, str]] = set()
        link_cands: list[dict[str, Any]] = []

        # Chiều 1: keyword của bài A xuất hiện trong thân đoạn bài B
        for a in arts_a:
            a_id = a["doc_id"]
            pat_a = patterns.get(a_id)
            ch_a = self_chunk_a.get(a_id)
            if pat_a is None or ch_a is None:
                continue
            ch_a_tokens = _token_set(_chunk_body(ch_a))
            for b_idx in _candidate_article_indices(kw_tokens_map[a_id], inv_b, arts_b):
                b = arts_b[b_idx]
                pair_key = (a_id, b["doc_id"])
                if pair_key in seen_pair_keys:
                    continue
                b_clean_full = b.get("clean_full_body", strip_promo_callouts(b["full_body"]))
                if pat_a.search(b_clean_full) is None:
                    continue
                if is_duplicate_article(a, b, jaccard_threshold=jaccard_threshold):
                    continue
                if keywords_overlap_phrase(a, b):
                    continue
                if bridge_leaks(a, b, ch_a):
                    continue
                if link_type in MUTUAL_LINK_TYPES and not mentions_back(a, b):
                    continue
                ch_b = _pick_best_chunk(b, pat_a, min_body_chars=min_body_chars)
                if ch_b is None:
                    continue
                if jaccard_similarity(ch_a_tokens, _token_set(_chunk_body(ch_b))) >= jaccard_threshold:
                    continue
                seen_pair_keys.add(pair_key)
                link_cands.append(
                    {
                        "link_type": link_type,
                        "bridge_entity": a["keyword"],
                        "doc_id_a": a_id,
                        "doc_id_b": b["doc_id"],
                        "url_a": a["url"],
                        "url_b": b["url"],
                        "topic_a": a["topic"],
                        "topic_b": b["topic"],
                        "heading_a": a["heading"],
                        "heading_b": b["heading"],
                        "keyword_a": a["keyword"],
                        "keyword_b": b["keyword"],
                        "chunk_id_a": ch_a["chunk_id"],
                        "chunk_id_b": ch_b["chunk_id"],
                        "chunk_a": ch_a["text"],
                        "chunk_b": ch_b["text"],
                    }
                )

        # Chiều 2: keyword của bài B xuất hiện trong thân đoạn bài A
        for b in arts_b:
            b_id = b["doc_id"]
            pat_b = patterns.get(b_id)
            ch_b = self_chunk_b.get(b_id)
            if pat_b is None or ch_b is None:
                continue
            ch_b_tokens = _token_set(_chunk_body(ch_b))
            for a_idx in _candidate_article_indices(kw_tokens_map[b_id], inv_a, arts_a):
                a = arts_a[a_idx]
                pair_key = (a["doc_id"], b_id)
                if pair_key in seen_pair_keys:
                    continue
                a_clean_full = a.get("clean_full_body", strip_promo_callouts(a["full_body"]))
                if pat_b.search(a_clean_full) is None:
                    continue
                if is_duplicate_article(a, b, jaccard_threshold=jaccard_threshold):
                    continue
                if keywords_overlap_phrase(a, b):
                    continue
                if bridge_leaks(b, a, ch_b):
                    continue
                if link_type in MUTUAL_LINK_TYPES and not mentions_back(b, a):
                    continue
                ch_a = _pick_best_chunk(a, pat_b, min_body_chars=min_body_chars)
                if ch_a is None:
                    continue
                if jaccard_similarity(_token_set(_chunk_body(ch_a)), ch_b_tokens) >= jaccard_threshold:
                    continue
                seen_pair_keys.add(pair_key)
                link_cands.append(
                    {
                        "link_type": link_type,
                        "bridge_entity": b["keyword"],
                        "doc_id_a": a["doc_id"],
                        "doc_id_b": b_id,
                        "url_a": a["url"],
                        "url_b": b["url"],
                        "topic_a": a["topic"],
                        "topic_b": b["topic"],
                        "heading_a": a["heading"],
                        "heading_b": b["heading"],
                        "keyword_a": a["keyword"],
                        "keyword_b": b["keyword"],
                        "chunk_id_a": ch_a["chunk_id"],
                        "chunk_id_b": ch_b["chunk_id"],
                        "chunk_a": ch_a["text"],
                        "chunk_b": ch_b["text"],
                    }
                )

        candidates_by_link[link_type] = link_cands

    return candidates_by_link


def select_balanced_pairs(
    candidates_by_link: Mapping[str, Sequence[dict[str, Any]]],
    target_total: int = 350,
    max_per_article: int = 3,
    seed: int = 42,
) -> list[dict[str, Any]]:
    """Chọn cân bằng (~1/3 mỗi loại liên kết) theo kiểu round-robin, mỗi bài tối đa `max_per_article` cặp.

    Loại nào hết ứng viên trước khi đủ quota thì các loại còn lại bù cho đủ `target_total`.
    """
    rng = random.Random(seed)
    link_names = [lt[0] for lt in LINK_TYPES]

    base = target_total // len(link_names)
    rem = target_total % len(link_names)
    quotas = {name: base + (1 if idx < rem else 0) for idx, name in enumerate(link_names)}

    pools: dict[str, list[dict[str, Any]]] = {}
    for name in link_names:
        items = list(candidates_by_link.get(name, []))
        items.sort(key=lambda x: (x["doc_id_a"], x["doc_id_b"]))
        rng.shuffle(items)
        pools[name] = items

    selected: list[dict[str, Any]] = []
    per_link_selected: Counter[str] = Counter()
    article_usage: Counter[str] = Counter()
    seen_article_pairs: set[tuple[str, str]] = set()
    cursors = {name: 0 for name in link_names}

    # Vòng 1 theo quota; vòng 2 bỏ quota để loại còn ứng viên bù phần thiếu.
    for phase_quotas in (quotas, {name: target_total for name in link_names}):
        made_progress = True
        while made_progress and len(selected) < target_total:
            made_progress = False
            for name in link_names:
                if per_link_selected[name] >= phase_quotas[name] or len(selected) >= target_total:
                    continue
                pool = pools[name]
                idx = cursors[name]
                while idx < len(pool):
                    cand = pool[idx]
                    idx += 1
                    a_id, b_id = cand["doc_id_a"], cand["doc_id_b"]
                    pair_key = (min(a_id, b_id), max(a_id, b_id))
                    if pair_key in seen_article_pairs:
                        continue
                    if article_usage[a_id] >= max_per_article or article_usage[b_id] >= max_per_article:
                        continue
                    selected.append(cand)
                    per_link_selected[name] += 1
                    article_usage[a_id] += 1
                    article_usage[b_id] += 1
                    seen_article_pairs.add(pair_key)
                    made_progress = True
                    break
                cursors[name] = idx

    return [{"pair_id": f"mh_pair_{i:04d}", **item} for i, item in enumerate(selected, start=1)]


def format_summary_table(
    pairs: Sequence[Mapping[str, Any]],
    candidates_by_link: Mapping[str, Sequence[Mapping[str, Any]]],
) -> str:
    """In bảng Markdown thống kê số cặp theo từng loại liên kết."""
    counts = Counter(p["link_type"] for p in pairs)
    article_counts: Counter[str] = Counter()
    for p in pairs:
        article_counts[p["doc_id_a"]] += 1
        article_counts[p["doc_id_b"]] += 1

    lines = [
        "### Multi-Hop Article Pairs Summary (`data/multihop_pairs.jsonl`)",
        "",
        "| Link Type | Candidates | Selected Pairs | Share |",
        "|---|---:|---:|---:|",
    ]
    total_sel = len(pairs)
    total_cand = sum(len(candidates_by_link.get(lt[0], [])) for lt in LINK_TYPES)
    for name, _, _ in LINK_TYPES:
        c_cand = len(candidates_by_link.get(name, []))
        c_sel = counts.get(name, 0)
        share = (100.0 * c_sel / total_sel) if total_sel else 0.0
        lines.append(f"| {name} | {c_cand:,} | {c_sel:,} | {share:.1f}% |")
    total_share = 100.0 if total_sel else 0.0
    lines.append(f"| **Total** | **{total_cand:,}** | **{total_sel:,}** | **{total_share:.1f}%** |")
    lines.append("")
    max_used = max(article_counts.values()) if article_counts else 0
    lines.append(
        f"- Unique articles used: **{len(article_counts):,}** | Max pairs per article: **{max_used}**"
    )
    return "\n".join(lines)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(description="Chọn cặp bài liên kết cho tập multi-hop (P7).")
    parser.add_argument("--chunks", type=Path, default=Path("data/chunks.jsonl"), help="Đường dẫn file chunks.jsonl.")
    parser.add_argument("--out", type=Path, default=Path("data/multihop_pairs.jsonl"), help="Đường dẫn file đầu ra.")
    parser.add_argument("--target", type=int, default=350, help="Tổng số cặp mục tiêu (~1/3 mỗi loại).")
    parser.add_argument("--max-per-article", type=int, default=3, help="Số cặp tối đa mỗi bài được xuất hiện.")
    parser.add_argument("--min-syllables", type=int, default=2, help="Số âm tiết tối thiểu của keyword cầu nối.")
    parser.add_argument("--jaccard-threshold", type=float, default=0.6, help="Ngưỡng Jaccard loại bài/đoạn trùng nội dung.")
    parser.add_argument("--seed", type=int, default=42, help="Seed chọn ngẫu nhiên.")
    parser.add_argument("--inspect", type=int, default=0, help="In ngẫu nhiên N cặp để kiểm tra tay (vd: --inspect 20).")
    args = parser.parse_args()

    chunks = read_jsonl(args.chunks)
    articles = group_chunks_by_article(chunks)
    logger.info("Đã nạp %d đoạn từ %d bài viết.", len(chunks), len(articles))

    candidates_by_link = find_candidate_pairs(
        articles,
        min_syllables=args.min_syllables,
        jaccard_threshold=args.jaccard_threshold,
    )
    pairs = select_balanced_pairs(
        candidates_by_link,
        target_total=args.target,
        max_per_article=args.max_per_article,
        seed=args.seed,
    )

    write_jsonl(pairs, args.out)
    logger.info("Đã ghi %d cặp vào %s", len(pairs), args.out)
    print()
    print(format_summary_table(pairs, candidates_by_link))

    if args.inspect > 0 and pairs:
        rng = random.Random(args.seed + 1)
        sample = rng.sample(pairs, min(args.inspect, len(pairs)))
        print(f"\n### Random Inspection Sample ({len(sample)} pairs)\n")
        for p in sample:
            print(
                f"- **{p['pair_id']}** [{p['link_type']}] | Bridge: `{p['bridge_entity']}`\n"
                f"  - A ({p['doc_id_a']} / {p['chunk_id_a']}): {p['heading_a']}\n"
                f"  - B ({p['doc_id_b']} / {p['chunk_id_b']}): {p['heading_b']}"
            )


if __name__ == "__main__":
    main()
