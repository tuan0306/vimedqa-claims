"""Bước 3: truy xuất (BM25, dense, RRF) và độ đo truy xuất.

Phần cần GPU (mã hóa bge-m3, rerank) nằm ở scripts/run_retrieval.py; file này chỉ có hàm thuần, chạy được ở local.
"""

from __future__ import annotations

import re

import bm25s
import numpy as np

_TOKEN = re.compile(r"\w+")


def tokenize(text: str) -> list[str]:
    """Tách theo âm tiết, chữ thường, bỏ dấu câu. Dùng chung cho đoạn và câu hỏi."""
    return _TOKEN.findall(text.lower())


class BM25:
    """Bọc bm25s, nhận sẵn token (để tự quyết định cách tách token tiếng Việt)."""

    def __init__(self, corpus_tokens: list[list[str]]):
        self.n = len(corpus_tokens)
        self.model = bm25s.BM25()
        self.model.index(corpus_tokens, show_progress=False)
        self.vocab = self.model.vocab_dict

    def search(self, queries_tokens: list[list[str]], k: int) -> list[list[tuple[int, float]]]:
        """Trả về, cho mỗi truy vấn, tối đa k cặp (chỉ số đoạn, điểm) với điểm > 0, điểm giảm dần.

        shortcut: hòa điểm đúng ở ranh giới top-k thì đoạn nào được chọn vẫn tùy bm25s; chưa gặp (Kaggle và local
        cho cùng tập đoạn ở cả 500 câu), sửa nếu sau này thấy tập khác nhau.
        """
        out: list[list[tuple[int, float]]] = []
        for toks in queries_tokens:
            toks = [t for t in toks if t in self.vocab]  # từ lạ làm bm25s báo lỗi
            if not toks:
                out.append([])
                continue
            # numpy: "auto" dùng JAX nếu có (Kaggle), JAX chiếm sẵn 75% VRAM làm reranker hết bộ nhớ
            ids, scores = self.model.retrieve([toks], k=min(k, self.n), show_progress=False,
                                              backend_selection="numpy")
            hits = [(int(i), float(s)) for i, s in zip(ids[0], scores[0]) if s > 0]
            out.append(sorted(hits, key=lambda x: (-x[1], x[0])))  # hòa điểm: theo chỉ số đoạn, để mọi máy cho cùng thứ tự
        return out


def dense_search(query_emb: np.ndarray, chunk_emb: np.ndarray, k: int) -> list[list[tuple[int, float]]]:
    """Tích vô hướng (vector đã chuẩn hóa thì bằng cosine). Trả top-k (chỉ số, điểm) cho mỗi truy vấn."""
    scores = query_emb.astype(np.float32) @ chunk_emb.astype(np.float32).T
    k = min(k, scores.shape[1])
    top = np.argpartition(-scores, k - 1, axis=1)[:, :k]
    out = []
    for row, idx in zip(scores, top):
        idx = idx[np.lexsort((idx, -row[idx]))]  # điểm giảm dần, hòa điểm theo chỉ số đoạn
        out.append([(int(i), float(row[i])) for i in idx])
    return out


def rrf(rankings: list[list], k: int = 60, top: int | None = None) -> list[tuple]:
    """Reciprocal Rank Fusion (Cormack et al., 2009): điểm = tổng 1/(k + hạng), hạng bắt đầu từ 1.

    Hòa điểm thì giữ thứ tự xuất hiện đầu tiên, để kết quả không phụ thuộc thứ tự băm.
    """
    score: dict = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking, 1):
            score[item] = score.get(item, 0.0) + 1.0 / (k + rank)
    fused = sorted(score.items(), key=lambda x: -x[1])  # sorted ổn định
    return fused[:top] if top else fused


def _squash(text: str) -> str:
    return " ".join(text.split())


def gold_chunk_ids(question: dict, chunks: list[dict], window: int = 60) -> set[str]:
    """Đoạn "đúng" của một câu hỏi, chỉ xét các đoạn của đúng bài gốc.

    Ưu tiên đoạn chứa trọn context gốc. Nếu context vắt qua hai đoạn (khoảng 15% câu), lấy các đoạn
    chứa `window` ký tự đầu hoặc cuối của context. Trên test 400 + val 100, mọi câu đều có đoạn đúng.
    """
    ctx = _squash(question["context"])
    own = [(c["chunk_id"], _squash(c["text"])) for c in chunks if c["url"] == question["article_url"]]
    full = {cid for cid, t in own if ctx in t}
    if full:
        return full
    head, tail = ctx[:window], ctx[-window:]
    return {cid for cid, t in own if head in t or tail in t}


def retrieval_metrics(
    questions: list[dict],
    runs: dict[str, list[str]],
    url_of: dict[str, str],
    gold: dict[str, set[str]],
    ks: tuple[int, ...] = (1, 5, 10),
) -> dict[str, float]:
    """Độ đo trung bình trên các câu hỏi.

    - R@k (mức bài): trong top-k đoạn có đoạn thuộc bài gốc (`article_url`).
    - MRR (mức bài): 1/hạng của đoạn đầu tiên thuộc bài gốc, 0 nếu không có trong danh sách.
    - Hit@k (mức đoạn): trong top-k có đoạn đúng (xem gold_chunk_ids).
    """
    n = len(questions)
    m = {f"R@{k}": 0.0 for k in ks} | {"MRR": 0.0} | {f"Hit@{k}": 0.0 for k in ks}
    for q in questions:
        ranked = runs.get(q["question_idx"], [])
        same = [url_of[cid] == q["article_url"] for cid in ranked]
        first = same.index(True) + 1 if True in same else None
        if first:
            m["MRR"] += 1 / first
        for k in ks:
            m[f"R@{k}"] += bool(first and first <= k)
            m[f"Hit@{k}"] += any(cid in gold[q["question_idx"]] for cid in ranked[:k])
    return {name: v / n for name, v in m.items()}
