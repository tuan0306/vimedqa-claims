"""Độ đo tự động và kiểm định thống kê cho bước đánh giá (N6).

Gồm: ROUGE-L, BLEU-4 (cùng tokenizer âm tiết tiếng Việt), BERTScore (xlm-roberta-large),
bootstrap CI 95%, kiểm định McNemar (exact binomial) và Cohen's kappa.
"""

from __future__ import annotations

import math
import unicodedata
from collections import Counter

import numpy as np
from rouge_score import rouge_scorer
from scipy.stats import binomtest

from src.retrieval import tokenize as _retrieval_tokenize


def _tokenize(text: str) -> list[str]:
    """Chuẩn hóa NFC và tách theo âm tiết, chữ thường, giữ dấu tiếng Việt."""
    return _retrieval_tokenize(unicodedata.normalize("NFC", text))


class _SyllableTokenizer:
    """Bọc tokenizer âm tiết theo giao diện mà rouge_score yêu cầu."""

    def tokenize(self, text: str) -> list[str]:
        return _tokenize(text)


def _validate_same_length(xs: list, ys: list, name_x: str, name_y: str) -> None:
    if len(xs) != len(ys):
        raise ValueError(f"{name_x} và {name_y} phải có cùng độ dài ({len(xs)} != {len(ys)})")


def _ngrams(tokens: list[str], n: int) -> Counter[tuple[str, ...]]:
    return Counter(tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1))


def rouge_l(preds: list[str], refs: list[str]) -> list[float]:
    """ROUGE-L F1 cho từng cặp (dự đoán, đáp án mẫu) với tokenizer âm tiết tiếng Việt."""
    _validate_same_length(preds, refs, "preds", "refs")
    scorer = rouge_scorer.RougeScorer(["rougeL"], tokenizer=_SyllableTokenizer())
    return [float(scorer.score(ref, pred)["rougeL"].fmeasure) for pred, ref in zip(preds, refs)]


def bertscore_f1(preds: list[str], refs: list[str]) -> list[float]:
    """BERTScore F1 thô với xlm-roberta-large (import bert_score khi gọi để tránh bắt buộc trên local)."""
    _validate_same_length(preds, refs, "preds", "refs")
    if not preds:
        return []
    from bert_score import score as _bert_score

    _, _, f1 = _bert_score(
        preds,
        refs,
        model_type="xlm-roberta-large",
        rescale_with_baseline=False,
        verbose=False,
    )
    return [float(x) for x in f1.tolist()]


def bleu(preds: list[str], refs: list[str]) -> float:
    """BLEU-4 corpus-level (Papineni et al., 2002) dùng chung tokenizer âm tiết với ROUGE-L."""
    _validate_same_length(preds, refs, "preds", "refs")
    if not preds:
        return 0.0

    clipped = [0, 0, 0, 0]
    total = [0, 0, 0, 0]
    pred_len = 0
    ref_len = 0

    for pred, ref in zip(preds, refs):
        p_toks = _tokenize(pred)
        r_toks = _tokenize(ref)
        pred_len += len(p_toks)
        ref_len += len(r_toks)
        for k in range(4):
            n = k + 1
            if len(p_toks) < n:
                continue
            p_counts = _ngrams(p_toks, n)
            r_counts = _ngrams(r_toks, n)
            total[k] += sum(p_counts.values())
            clipped[k] += sum(min(cnt, r_counts[ng]) for ng, cnt in p_counts.items())

    if pred_len == 0 or any(t == 0 or c == 0 for c, t in zip(clipped, total)):
        return 0.0

    bp = 1.0 if pred_len > ref_len else math.exp(1.0 - ref_len / pred_len)
    log_prec = sum(math.log(c / t) for c, t in zip(clipped, total)) / 4.0
    return float(bp * math.exp(log_prec))


def bootstrap_ci(scores: list[float], n: int = 1000, seed: int = 42) -> tuple[float, float, float]:
    """Trả về (trung bình, cận dưới 95%, cận trên 95%) bằng bootstrap có hoàn lại."""
    if not scores:
        raise ValueError("scores không được rỗng")
    if n <= 0:
        raise ValueError(f"n phải lớn hơn 0 (nhận {n})")

    arr = np.asarray(scores, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(n, len(arr)))
    boot_means = arr[idx].mean(axis=1)
    lo, hi = np.percentile(boot_means, [2.5, 97.5])
    return (float(arr.mean()), float(lo), float(hi))


def mcnemar(a: list[bool], b: list[bool]) -> float:
    """Kiểm định McNemar hai phía bản chính xác (binomial) cho hai danh sách kết quả Đúng/Sai."""
    _validate_same_length(a, b, "a", "b")
    n10 = sum(bool(x) and not bool(y) for x, y in zip(a, b))
    n01 = sum(not bool(x) and bool(y) for x, y in zip(a, b))
    if n10 + n01 == 0:
        return 1.0
    return float(binomtest(min(n10, n01), n10 + n01, p=0.5, alternative="two-sided").pvalue)


def cohen_kappa(l1: list[str], l2: list[str]) -> float:
    """Hệ số đồng thuận Cohen's kappa giữa hai người chấm."""
    _validate_same_length(l1, l2, "l1", "l2")
    n = len(l1)
    if n == 0:
        raise ValueError("l1 và l2 không được rỗng")

    po = sum(x == y for x, y in zip(l1, l2)) / n
    c1 = Counter(l1)
    c2 = Counter(l2)
    pe = sum((c1[lb] / n) * (c2[lb] / n) for lb in (set(c1) | set(c2)))
    if math.isclose(1.0 - pe, 0.0):
        return 1.0 if math.isclose(po, 1.0) else 0.0
    return float((po - pe) / (1.0 - pe))
