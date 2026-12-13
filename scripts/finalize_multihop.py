"""Ghép tập multihop cuối: câu đã qua kiểm tra rò rỉ truy xuất (BM25, bge-m3, RRF, rerank; chạy trên GPU) + kiểm tra tự động.

Đầu vào: multihop_raw_v2.jsonl (đã qua build_multihop: bằng chứng nguyên văn, tên thực thể ẩn không có trong câu hỏi),
multihop_pairs_v2.jsonl, multihop_leak_v2_selected.tsv (thứ hạng bài được nêu/bài ẩn của các câu đã chọn, mỗi bài ẩn một câu).
Chạy: python -m scripts.finalize_multihop
"""

from __future__ import annotations

import json
import re
from collections import Counter

from scripts.check_multihop_retrieval import named_side
from src.data import normalize_text, read_jsonl

_WS = re.compile(r"\s+")


def _n(s: str) -> str:
    return _WS.sub(" ", normalize_text(s)).lower().strip()


def aliases(pair: dict, side: str) -> set[str]:
    """Tên của bài ẩn: keyword, heading và phần trong ngoặc (vd 'Chảy máu cam (chảy máu mũi)')."""
    out = set()
    for f in (f"keyword_{side}", f"heading_{side}"):
        v = _n(pair[f])
        out.add(re.sub(r"\(.*?\)", "", v).strip())
        out.update(m.strip() for m in re.findall(r"\((.*?)\)", v))
    return {a for a in out if len(a) >= 4}


def main() -> None:
    raw = {r["pair_id"]: r for r in read_jsonl("data/multihop_raw_v2.jsonl")}
    pairs = {p["pair_id"]: p for p in read_jsonl("data/multihop_pairs_v2.jsonl")}
    lines = open("data/multihop_leak_v2_selected.tsv", encoding="utf-8").read().split("\n")
    head, rows = lines[0].split(), [l.split() for l in lines[1:] if l.strip()]
    out = []
    for i, row in enumerate(rows, 1):
        rk = dict(zip(head[1:], map(int, row[1:])))
        r, p = raw[row[0]], pairs[row[0]]
        ns = named_side(r, p)  # cùng cách chọn bên với lúc tính thứ hạng rò rỉ
        hs = "b" if ns == "a" else "a"
        q = _n(r["question"])
        assert all(rk[k] > 5 for k in ("bm25_hidden", "dense_hidden", "rrf_hidden", "rerank_hidden")), row[0]
        assert rk["rerank_named"] <= 5, row[0]
        leak = [a for a in aliases(p, hs) | {_n(r["hidden_entity"])} if a in q]
        assert not leak, (row[0], leak)
        assert _n(r["hidden_entity"]) in _n(r["answer"]) or any(a in _n(r["answer"]) for a in aliases(p, hs)), row[0]
        assert r["question"].rstrip().endswith("?"), row[0]
        out.append({
            "question_id": f"mhf_{i:03d}", "pair_id": r["pair_id"], "link_type": r["link_type"],
            "named_entity": r["named_entity"], "hidden_entity": r["hidden_entity"],
            "question": r["question"], "answer": r["answer"],
            "named_doc_id": p[f"doc_id_{ns}"], "hidden_doc_id": p[f"doc_id_{hs}"],
            "named_chunk_id": p[f"chunk_id_{ns}"], "hidden_chunk_id": p[f"chunk_id_{hs}"],
            "evidence_named": r[f"evidence_{ns}"], "evidence_hidden": r[f"evidence_{hs}"],
            "retrieval_rank": rk,
        })
    assert len({o["hidden_doc_id"] for o in out}) == len(out), "bài ẩn trùng"
    assert len({_n(o["question"]) for o in out}) == len(out), "câu hỏi trùng"
    with open("data/multihop_final.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(o, ensure_ascii=False) + "\n" for o in out)
    print(len(out), dict(Counter(o["link_type"] for o in out)))


if __name__ == "__main__":
    main()
