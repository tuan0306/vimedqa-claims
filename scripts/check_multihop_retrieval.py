"""Kiểm tra rò rỉ của tập multi-hop bằng truy xuất thật (bước 8).

Câu hỏi multi-hop chỉ nêu tên thực thể ở bài A. Nếu truy xuất chỉ bằng câu hỏi đã lấy được luôn bài B (bài của thực
thể ẩn) thì câu hỏi đó thực chất là một bước. Script tính thứ hạng tốt nhất của bài A và bài B trong BM25, dense
(bge-m3) và RRF, đúng cấu hình `run_retrieval.py` (chưa có rerank: B nằm ngoài top-20 RRF thì không thể vào top-5
sau rerank, nên hạng RRF là cận trên chặt cho rò rỉ).

Chạy (CPU được, khoảng vài phút cho 200 câu; cần sentence-transformers):
    python -m scripts.check_multihop_retrieval --raw data/multihop_raw.jsonl --out data/multihop_leak.jsonl
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

from src.data import normalize_text, read_jsonl
from src.retrieval import BM25, dense_search, rrf, tokenize

_WS = re.compile(r"\s+")


def _n(s: str) -> str:
    return _WS.sub(" ", normalize_text(s)).lower()


def named_side(rec: dict, pair: dict) -> str:
    """Bên (a/b) của bài chứa thực thể được nêu tên trong câu hỏi.

    Bài ẩn là bài có keyword trùng thực thể cầu nối; bài còn lại là bài được nêu tên. Nếu keyword không khớp
    (cầu nối nằm ở heading) thì thử khớp tên thực thể được nêu.
    """
    br = _n(rec["bridge_entity"])
    for s in "ab":
        k = _n(pair[f"keyword_{s}"])
        if k == br or br in k or k in br:
            return "b" if s == "a" else "a"
    ne = _n(rec["named_entity"])
    for s in "ab":
        k = _n(pair[f"keyword_{s}"])
        if ne in k or k in ne or ne in _n(pair[f"heading_{s}"]):
            return s
    raise ValueError(f"{rec['question_id']}: không xác định được bài của '{rec['named_entity']}'")


def best_rank(ranked_docs: list[str], doc: str) -> int:
    """Hạng (từ 1) của lần xuất hiện đầu tiên của bài; 999 nếu không có trong danh sách."""
    return ranked_docs.index(doc) + 1 if doc in ranked_docs else 999


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/multihop_raw.jsonl")
    ap.add_argument("--pairs", default="data/multihop_pairs.jsonl")
    ap.add_argument("--data-dir", type=Path, default=Path("data"))
    ap.add_argument("--out", default="data/multihop_leak.jsonl")
    ap.add_argument("--top-each", type=int, default=20)
    ap.add_argument("--no-dense", action="store_true", help="chỉ BM25 (máy yếu, không cần torch); dense và RRF bỏ qua")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    recs = read_jsonl(args.raw)
    pairs = {p["pair_id"]: p for p in read_jsonl(args.pairs)}
    chunks = read_jsonl(args.data_dir / "chunks.jsonl")
    ids = (args.data_dir / "index" / "chunk_ids.txt").read_text(encoding="utf-8").split()
    by_id = {c["chunk_id"]: c for c in chunks}
    doc_of = [by_id[i]["doc_id"] for i in ids]
    methods = ("bm25",) if args.no_dense else ("bm25", "dense", "rrf")
    if not args.no_dense:
        emb = np.load(args.data_dir / "index" / "chunk_emb.npy")
        from sentence_transformers import SentenceTransformer  # import muộn: chỉ máy chạy dense mới cần

        import torch
        model = SentenceTransformer("BAAI/bge-m3", device="cuda" if torch.cuda.is_available() else "cpu")
        q_emb = model.encode([r["question"] for r in recs], normalize_embeddings=True, convert_to_numpy=True, batch_size=16)

    bm = BM25([tokenize(by_id[i]["text"]) for i in ids])
    k = args.top_each
    b_hits = bm.search([tokenize(r["question"]) for r in recs], k)
    d_hits = [[] for _ in recs] if args.no_dense else dense_search(q_emb, emb, k)

    out = []
    for r, b, d in zip(recs, b_hits, d_hits):
        p = pairs[r["pair_id"]]
        s = named_side(r, p)
        a_doc, h_doc = p[f"doc_id_{s}"], p["doc_id_b" if s == "a" else "doc_id_a"]
        row = {"question_id": r["question_id"], "named_doc": a_doc, "hidden_doc": h_doc}
        rankings = {"bm25": [i for i, _ in b]}
        if not args.no_dense:
            rankings["dense"] = [i for i, _ in d]
            rankings["rrf"] = [i for i, _ in rrf([rankings["bm25"], rankings["dense"]], k=60, top=k)]
        for name, ranked in rankings.items():
            docs = [doc_of[i] for i in ranked]
            row[f"{name}_named"], row[f"{name}_hidden"] = best_rank(docs, a_doc), best_rank(docs, h_doc)
        out.append(row)

    Path(args.out).write_text("\n".join(json.dumps(o, ensure_ascii=False) for o in out) + "\n", encoding="utf-8")
    n = len(out)
    for m in methods:
        h5 = sum(o[f"{m}_hidden"] <= 5 for o in out)
        h10 = sum(o[f"{m}_hidden"] <= 10 for o in out)
        a5 = sum(o[f"{m}_named"] <= 5 for o in out)
        both = sum(o[f"{m}_named"] <= 5 and o[f"{m}_hidden"] <= 5 for o in out)
        print(f"{m:6s} bài A top-5 {a5}/{n} | bài B (ẩn) top-5 {h5}/{n}, top-10 {h10}/{n} | cả hai top-5 {both}/{n}")


if __name__ == "__main__":
    main()
