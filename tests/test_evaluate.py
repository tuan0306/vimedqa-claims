import math
import sys
import types
import unicodedata

import numpy as np
import pytest

from src.evaluate import (
    bertscore_f1,
    bleu,
    bootstrap_ci,
    cohen_kappa,
    mcnemar,
    rouge_l,
)


def test_rouge_l_vietnamese_diacritics_not_zero():
    preds = ["Đau đầu, sốt nhẹ, uống thuốc đúng liều lượng!"]
    refs = ["đau đầu sốt nhẹ uống thuốc đúng liều lượng"]
    scores = rouge_l(preds, refs)
    assert scores == [pytest.approx(1.0)]


def test_rouge_l_nfc_nfd_and_partial_match():
    ref = unicodedata.normalize("NFC", "Viêm phế quản cấp tính ở trẻ nhỏ")
    pred_nfd = unicodedata.normalize("NFD", "viêm phế quản cấp tính ở trẻ nhỏ")
    assert rouge_l([pred_nfd], [ref]) == [pytest.approx(1.0)]

    partial = rouge_l(["viêm phế quản"], [ref])[0]
    assert 0.0 < partial < 1.0
    assert rouge_l(["hoàn toàn khác"], [ref]) == [0.0]
    assert rouge_l([""], [""]) == [0.0]


def test_rouge_l_length_mismatch_raises():
    with pytest.raises(ValueError):
        rouge_l(["a"], ["a", "b"])


def test_bleu_vietnamese_diacritics_exact_match():
    preds = ["Thuốc paracetamol giúp giảm đau và hạ sốt nhanh chóng."]
    refs = ["thuốc paracetamol giúp giảm đau và hạ sốt nhanh chóng"]
    assert bleu(preds, refs) == pytest.approx(1.0)


def test_bleu_corpus_hand_calculated_clipped_and_bp():
    refs = ["a b c d e", "a b c d"]
    preds = ["a b c d", "a b b d"]
    # n=1: 7/8, n=2: 4/6, n=3: 2/4, n=4: 1/2; pred_len=8, ref_len=9 -> bp=exp(1 - 9/8)
    expected = math.exp(1.0 - 9.0 / 8.0) * ((7 / 8) * (4 / 6) * (2 / 4) * (1 / 2)) ** 0.25
    assert bleu(preds, refs) == pytest.approx(expected)


def test_bleu_short_empty_and_mismatch():
    assert bleu([], []) == 0.0
    assert bleu([""], [""]) == 0.0
    assert bleu(["thuốc giảm đau"], ["thuốc giảm đau"]) == 0.0  # ít hơn 4 âm tiết -> 4-gram = 0
    with pytest.raises(ValueError):
        bleu(["a b c d"], [])


def test_bootstrap_ci_reproducible_and_bounds():
    scores = [0.1, 0.4, 0.6, 0.8, 1.0]
    m1, lo1, hi1 = bootstrap_ci(scores, n=500, seed=42)
    m2, lo2, hi2 = bootstrap_ci(scores, n=500, seed=42)
    assert (m1, lo1, hi1) == (m2, lo2, hi2)
    assert m1 == pytest.approx(sum(scores) / len(scores))
    assert lo1 <= m1 <= hi1


def test_bootstrap_ci_constant_and_validation():
    assert bootstrap_ci([0.5, 0.5, 0.5, 0.5], n=200, seed=7) == (0.5, 0.5, 0.5)
    with pytest.raises(ValueError):
        bootstrap_ci([])
    with pytest.raises(ValueError):
        bootstrap_ci([1.0], n=0)


def test_mcnemar_hand_calculated():
    # n10=10, n01=0 -> 2 * 0.5**10
    a1 = [True] * 10 + [True, False]
    b1 = [False] * 10 + [True, False]
    assert mcnemar(a1, b1) == pytest.approx(2 * (0.5**10))

    # n10=8, n01=2 -> 2 * (C(10,0) + C(10,1) + C(10,2)) / 1024 = 112/1024
    a2 = [True] * 8 + [False] * 2 + [True]
    b2 = [False] * 8 + [True] * 2 + [True]
    assert mcnemar(a2, b2) == pytest.approx(112 / 1024)
    assert mcnemar(b2, a2) == pytest.approx(mcnemar(a2, b2))

    # Cân bằng n10=4, n01=4 -> p=1.0; không lệch -> p=1.0
    assert mcnemar([True] * 4 + [False] * 4, [False] * 4 + [True] * 4) == pytest.approx(1.0)
    assert mcnemar([True, False], [True, False]) == pytest.approx(1.0)


def test_mcnemar_length_mismatch_raises():
    with pytest.raises(ValueError):
        mcnemar([True], [True, False])


def test_cohen_kappa_hand_calculated():
    # 2 lớp: po = 0.7, pe = 0.6*0.5 + 0.4*0.5 = 0.5 -> kappa = 0.4
    l1 = ["DUNG"] * 4 + ["SAI"] * 3 + ["DUNG"] * 2 + ["SAI"]
    l2 = ["DUNG"] * 4 + ["SAI"] * 3 + ["SAI"] * 2 + ["DUNG"]
    assert cohen_kappa(l1, l2) == pytest.approx(0.4)
    assert cohen_kappa(l2, l1) == pytest.approx(0.4)

    # 3 lớp: po = 0.7, pe = 0.5^2 + 0.3^2 + 0.2^2 = 0.38 -> kappa = 0.32 / 0.62
    m1 = ["DUNG"] * 4 + ["MOT_PHAN"] * 2 + ["SAI"] + ["DUNG", "MOT_PHAN", "SAI"]
    m2 = ["DUNG"] * 4 + ["MOT_PHAN"] * 2 + ["SAI"] + ["MOT_PHAN", "SAI", "DUNG"]
    assert cohen_kappa(m1, m2) == pytest.approx((0.7 - 0.38) / (1.0 - 0.38))


def test_cohen_kappa_edge_cases_and_validation():
    assert cohen_kappa(["DUNG", "SAI"], ["DUNG", "SAI"]) == pytest.approx(1.0)
    assert cohen_kappa(["A", "A", "B", "B"], ["A", "B", "A", "B"]) == pytest.approx(0.0)
    assert cohen_kappa(["DUNG", "DUNG"], ["DUNG", "DUNG"]) == pytest.approx(1.0)
    with pytest.raises(ValueError):
        cohen_kappa([], [])
    with pytest.raises(ValueError):
        cohen_kappa(["DUNG"], ["DUNG", "SAI"])


def test_bertscore_f1_mocked_lazy_import(monkeypatch):
    calls = {}
    fake_mod = types.ModuleType("bert_score")

    def fake_score(cands, refs, **kwargs):
        calls["cands"] = cands
        calls["refs"] = refs
        calls["kwargs"] = kwargs
        vals = np.array([0.85, 0.92], dtype=np.float32)
        return vals, vals, vals

    fake_mod.score = fake_score
    monkeypatch.setitem(sys.modules, "bert_score", fake_mod)

    assert bertscore_f1([], []) == []
    out = bertscore_f1(["câu một", "câu hai"], ["đáp án một", "đáp án hai"])
    assert out == [pytest.approx(0.85), pytest.approx(0.92)]
    assert all(isinstance(x, float) for x in out)
    assert calls["kwargs"]["model_type"] == "xlm-roberta-large"
    assert calls["kwargs"]["rescale_with_baseline"] is False

    with pytest.raises(ValueError):
        bertscore_f1(["a"], ["a", "b"])


def test_bertscore_f1_real_if_installed():
    pytest.importorskip("bert_score")
    scores = bertscore_f1(["thuốc hạ sốt paracetamol"], ["thuốc hạ sốt paracetamol"])
    assert len(scores) == 1
    assert 0.9 <= scores[0] <= 1.01
