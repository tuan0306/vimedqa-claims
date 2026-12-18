"""Bước 5: ngữ cảnh cho các baseline. Hàm thuần, chạy được ở local; gọi LLM ở scripts/run_baseline.py.

| Mã    | Ngữ cảnh                                                                 |
|-------|--------------------------------------------------------------------------|
| B0    | Không có                                                                 |
| B1    | Top-5 RRF chưa rerank (`runs/rrf_<split>.jsonl`)                         |
| B2    | Top-5 sau rerank (`retrieved_<split>.jsonl`, file dùng chung với CLAIMS) |
| B2-10 | Top-10 sau rerank (`runs/rerank_<split>.jsonl`)                          |
| Bstar | Đoạn context gốc của câu hỏi (ngữ cảnh vàng), kèm tiêu đề bài và mục     |
| B2g   | Chỉ tập multi-hop: 2 đoạn bằng chứng + 3 đoạn B2 đầu tiên không trùng    |
| B2+hop    | CLAIMS-Hop (GĐ3): 5 đoạn B2, rồi đoạn của bước nhảy (`question["hop_chunk_ids"]`)   |
| B2+S      | 5 đoạn B2, rồi các bản tóm tắt Full (`question["summaries"]`)                       |
| B2+hop+S  | 5 đoạn B2, đoạn bước nhảy, rồi tóm tắt Full                                         |

Trên tập multi-hop, Bstar là đúng 2 đoạn bằng chứng (đoạn bài được nêu tên, rồi đoạn bài ẩn).
"""

from __future__ import annotations

from pathlib import Path

from src.data import read_jsonl

# (file xếp hạng, số đoạn giữ lại); B0 và Bstar không đọc file xếp hạng
RUN_SOURCES: dict[str, tuple[str, int]] = {
    "B1": ("runs/rrf_{split}.jsonl", 5),
    "B2": ("retrieved_{split}.jsonl", 5),
    "B2-10": ("runs/rerank_{split}.jsonl", 10),
    "B2g": ("retrieved_{split}.jsonl", 5),
    "B2+hop": ("retrieved_{split}.jsonl", 5),
    "B2+S": ("retrieved_{split}.jsonl", 5),
    "B2+hop+S": ("retrieved_{split}.jsonl", 5),
}
CONFIGS = ("B0", "B1", "B2", "B2-10", "Bstar")
MULTIHOP_CONFIGS = (*CONFIGS, "B2g")
HOP_CONFIGS = ("B2+hop", "B2+S", "B2+hop+S")  # GĐ3, docs/giai_doan_3/README.md mục 3.1
GOLD_PLUS_RETRIEVED = 3  # B2g: số đoạn truy xuất thêm vào 2 đoạn bằng chứng
# Chặn trên độ dài ngữ cảnh: top-10 dài nhất hiện là 12.488 ký tự; 16k ký tự vẫn vừa max_model_len 8192
MAX_CONTEXT_CHARS = 16_000


def load_run(data_dir: Path, config: str, split: str) -> dict[str, list[str]]:
    """question_idx -> danh sách chunk_id đã xếp hạng, cắt còn số đoạn của cấu hình."""
    path, keep = RUN_SOURCES[config]
    return {r["question_idx"]: r["chunk_ids"][:keep] for r in read_jsonl(data_dir / path.format(split=split))}


def select_passages(
    config: str,
    question: dict,
    run: dict[str, list[str]] | None,
    text_of: dict[str, str],
    heading_of_url: dict[str, str],
) -> tuple[list[str], list[str]] | None:
    """Trả về (chunk_ids, đoạn văn) đưa vào LLM; None nghĩa là không có ngữ cảnh (B0)."""
    if config == "B0":
        return None
    if config == "Bstar" and "named_chunk_id" in question:  # multi-hop: 2 đoạn bằng chứng
        ids = [question["named_chunk_id"], question["hidden_chunk_id"]]
        return ids, [text_of[c] for c in ids]
    if config == "Bstar":
        # Cùng định dạng với đoạn trong kho: tiêu đề bài, tiêu đề mục, rồi nội dung
        heading = heading_of_url[question["article_url"]]
        return [], [f"{heading}\n{question['title']}\n\n{question['context']}"]
    ids = run[question["question_idx"]]
    if config in HOP_CONFIGS:
        hop = question["hop_chunk_ids"] if "hop" in config else []
        summaries = question["summaries"] if config.endswith("+S") else []
        return _with_extras(ids, [text_of[c] for c in ids], hop, [text_of[c] for c in hop], summaries)
    if config == "B2g":
        gold = [question["named_chunk_id"], question["hidden_chunk_id"]]
        ids = gold + [c for c in ids if c not in gold][:GOLD_PLUS_RETRIEVED]
    passages = [text_of[c] for c in ids]
    while len(passages) > 1 and sum(map(len, passages)) > MAX_CONTEXT_CHARS:  # bỏ đoạn hạng thấp nhất
        ids, passages = ids[:-1], passages[:-1]
    return ids, passages


def _with_extras(ids: list[str], base: list[str], hop: list[str], hop_texts: list[str], summaries: list[str]
                 ) -> tuple[list[str], list[str]]:
    """5 đoạn B2, rồi đoạn bước nhảy, rồi tóm tắt. Quá MAX_CONTEXT_CHARS thì bỏ tóm tắt cuối trước, rồi đoạn bước nhảy
    hạng thấp; không bao giờ bỏ đoạn B2 (cấu hình chỉ được thêm vào B2, không thay)."""
    hop, hop_texts, summaries = list(hop), list(hop_texts), list(summaries)
    while (hop_texts or summaries) and sum(map(len, base + hop_texts + summaries)) > MAX_CONTEXT_CHARS:
        if summaries:
            summaries.pop()
        else:
            hop.pop(), hop_texts.pop()
    return ids + hop, base + hop_texts + summaries
