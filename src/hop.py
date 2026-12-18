"""CLAIMS-Hop: bước truy xuất thứ hai, lấy thực thể cầu nối từ claim của đồ thị cục bộ (docs/giai_doan_3/README.md, 3.2).

1. keyword_index: keyword của mọi bài trong kho (chuẩn hóa bằng tokenize) -> các doc_id.
2. link_docs: keyword xuất hiện trọn cụm âm tiết trong văn bản claim, không có trong câu hỏi, bài chưa có trong top-5;
   xếp bài theo số claim nhắc tới, hòa thì theo điểm S3 cao nhất của các claim đó.
3. candidate_chunks + choose_hop: mọi đoạn của M bài đầu, chấm bằng reranker với câu hỏi, hoặc câu hỏi + claim cầu nối
   (bridge); giữ N đoạn điểm cao nhất. Chấm ở scripts/run_hop.py (Kaggle), chọn (M, N, truy vấn) ở local.
4. Ablation quy công (docs/giai_doan_4/README.md, 2.1): passages_as_claims (P-hop, quét đoạn B2 thay cho claim) và
   link_docs_by_nodes (chỉ khớp tên nút đồ thị). Không đổi link_docs.
Hàm thuần, không nạp model.
"""

from __future__ import annotations

import random
from collections import defaultdict
from collections.abc import Iterable

from src.retrieval import tokenize

QUERIES = ("q", "q+claim")


def _norm(text: str) -> str:
    return " ".join(tokenize(text or ""))


def keyword_index(chunks: Iterable[dict], min_syllables: int = 2) -> dict[str, set[str]]:
    """keyword đã chuẩn hóa -> các doc_id có keyword đó. Bỏ keyword ngắn hơn min_syllables âm tiết."""
    index: dict[str, set[str]] = defaultdict(set)
    for c in chunks:
        k = _norm(c.get("keyword"))
        if k and len(k.split()) >= min_syllables:
            index[k].add(c["doc_id"])
    return dict(index)


def _ngrams(tokens: list[str], max_n: int) -> set[str]:
    return {" ".join(tokens[i:i + n]) for n in range(1, max_n + 1) for i in range(len(tokens) - n + 1)}


def link_docs(claims: list[dict], question: str, exclude_docs: set[str], index: dict[str, set[str]]) -> list[dict]:
    """Bài ứng viên cho bước nhảy, đã xếp hạng: [{doc_id, n_claims, best_score, bridge}] (bridge: claim điểm S3 cao
    nhất nhắc tới bài). claims: [{text, score}] như question_claims_*.jsonl; claim trùng văn bản chỉ tính một lần."""
    max_n = max((len(k.split()) for k in index), default=0)
    in_question = _ngrams(tokenize(question), max_n)
    found: dict[str, dict] = {}
    for c in {c["text"]: c for c in claims}.values():
        for k in _ngrams(tokenize(c["text"]), max_n) & index.keys():
            if k in in_question:
                continue
            for d in index[k] - exclude_docs:
                f = found.setdefault(d, {"doc_id": d, "n_claims": 0, "best_score": float("-inf"), "bridge": "",
                                         "_seen": set()})
                if c["text"] in f["_seen"]:  # một claim nhắc hai keyword của cùng bài: tính một lần
                    continue
                f["_seen"].add(c["text"])
                f["n_claims"] += 1
                if c["score"] > f["best_score"]:
                    f["best_score"], f["bridge"] = c["score"], c["text"]
    ranked = sorted(found.values(), key=lambda f: (-f["n_claims"], -f["best_score"], f["doc_id"]))
    return [{k: v for k, v in f.items() if k != "_seen"} for f in ranked]


def passages_as_claims(chunk_ids: list[str], scores: list[float], text_of: dict[str, str]) -> list[dict]:
    """Ablation P-hop (docs/giai_doan_4/README.md, 2.1): mỗi đoạn B2 thành một "claim" để đưa vào link_docs,
    điểm là điểm rerank của đoạn (thay cho điểm S3 của claim)."""
    return [{"text": text_of[c], "score": s} for c, s in zip(chunk_ids, scores, strict=True)]


def link_docs_by_nodes(graph: dict, question: str, exclude_docs: set[str], index: dict[str, set[str]]) -> list[dict]:
    """Biến thể chỉ dùng đồ thị (GĐ4 2.1): bài có keyword trùng khớp (sau chuẩn hóa) tên nút hoặc một tên đã gộp vào
    nút (members). Cùng luật loại như link_docs: keyword có trong câu hỏi, bài đã có. Xếp theo bậc lớn nhất của các
    nút khớp, hòa theo doc_id: [{doc_id, degree, node}] (node: tên nút bậc lớn nhất)."""
    degree: dict[int, int] = defaultdict(int)
    for e in graph["edges"]:
        degree[e["u"]] += 1
        degree[e["v"]] += 1
    max_n = max((len(k.split()) for k in index), default=0)
    in_question = _ngrams(tokenize(question), max_n)
    found: dict[str, dict] = {}
    for node in graph["nodes"]:
        deg = degree[node["node_id"]]
        for k in ({_norm(x) for x in (node["name"], *node["members"])} & index.keys()) - in_question:
            for d in index[k] - exclude_docs:
                if d not in found or deg > found[d]["degree"]:
                    found[d] = {"doc_id": d, "degree": deg, "node": node["name"]}
    return sorted(found.values(), key=lambda f: (-f["degree"], f["doc_id"]))


def candidate_chunks(question: str, docs: list[dict], chunks_of_doc: dict[str, list[str]], max_docs: int
                     ) -> list[tuple[str, int, str, str]]:
    """Mọi đoạn của max_docs bài đầu: (chunk_id, hạng bài từ 0, truy vấn q, truy vấn q+claim). Chấm một lần cho mọi
    ứng viên, rồi choose_hop chọn (M, N, kiểu truy vấn) mà không cần chấm lại."""
    return [(cid, rank, question, f"{question} {d['bridge']}")
            for rank, d in enumerate(docs[:max_docs]) for cid in chunks_of_doc.get(d["doc_id"], [])]


def choose_hop(cands: list[list], m: int, n: int, query: str = "q") -> list[str]:
    """N đoạn điểm cao nhất trong các đoạn của M bài đầu. cands: [chunk_id, hạng bài, điểm q, điểm q+claim];
    hòa điểm thì giữ thứ tự gốc (bài hạng cao trước)."""
    assert query in QUERIES, query
    col = 2 if query == "q" else 3
    pool = [c for c in cands if c[1] < m]
    return [c[0] for c in sorted(pool, key=lambda c: -c[col])[:n]]


def split_multihop(ids: list[str], seen: set[str], n_dev: int = 60, seed: int = 42) -> dict[str, list[str]]:
    """Chia multi-hop: dev = các câu đã xem + câu lấy ngẫu nhiên (seed cố định) cho đủ n_dev; eval = phần còn lại.
    Giữ thứ tự gốc trong mỗi phần."""
    rest = [q for q in ids if q not in seen]
    extra = set(random.Random(seed).sample(rest, n_dev - len(seen & set(ids))))
    dev = [q for q in ids if q in seen or q in extra]
    return {"dev": dev, "eval": [q for q in ids if q not in set(dev)]}
