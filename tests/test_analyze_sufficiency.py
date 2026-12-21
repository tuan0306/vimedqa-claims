"""Test phân tích GĐ5: quy lỗi, tập con S, mẫu chấm tay, kappa."""

import random
from collections import Counter

from scripts.analyze_sufficiency import attribute, decompose, groups, main_tests
from scripts.check_sufficiency import pick, score, wilson


def suff(**kw):  # q -> (label, loai)
    return {q: {"label": "DU" if v == "DU" else "KHONG_DU", "loai": "KHONG" if v == "DU" else v} for q, v in kw.items()}


def test_attribute_order():
    b2 = suff(a="THIEU", b="THIEU", c="DU", d="DU", e="DU")
    full = suff(a="THIEU", b="THIEU", c="ROI_RAC", d="DU", e="SAI_LECH")
    wrong = {q: "SAI" for q in "abcd"} | {"e": "DUNG"}
    assert attribute(wrong, b2, full, bad={"a"}) == {
        "a": "lỗi dữ liệu", "b": "truy xuất không đủ", "c": "nén: ROI_RAC", "d": "sinh / suy luận"}  # e đúng nên không gán
    assert attribute(wrong, b2, b2, bad=set()) == {
        "a": "truy xuất không đủ", "b": "truy xuất không đủ", "c": "sinh / suy luận", "d": "sinh / suy luận"}


def test_groups_partition():
    b2, full = suff(a="THIEU", b="DU", c="DU", d="THIEU"), suff(a="THIEU", b="ROI_RAC", c="DU", d="DU")
    g = groups(b2, full, list("abcd"))
    assert g == {"S": ["a", "b"], "S'": ["b"], "S-S'": ["a"], "cả hai đủ": ["c"], "B2 không đủ": ["a", "d"]}


def test_decompose_sums_to_total_gap():
    raw, summ = suff(a="DU", b="DU", c="THIEU", d="THIEU"), suff(a="THIEU", b="DU", c="THIEU", d="DU")
    x, z = {q: "DUNG" for q in "abc"} | {"d": "SAI"}, {"a": "SAI", "b": "MOT_PHAN", "c": "DUNG", "d": "DUNG"}
    out = decompose(raw, summ, x, z, list("abcd"))
    assert out == {"nén (S')": (1, -1), "cả hai đủ": (1, -1), "cả hai không đủ": (1, 0), "chỉ tóm tắt đủ": (1, 1)}


def test_main_tests_direction_and_holm():
    ids = [f"q{i}" for i in range(20)]
    b2, full = {q: {"label": "DU", "loai": "KHONG"} for q in ids}, {q: {"label": "KHONG_DU", "loai": "THIEU"} for q in ids}
    b0, fl = {q: "DUNG" for q in ids}, {q: "SAI" for q in ids}
    res = main_tests(b2, full, b0, fl, ids, b2, full, ids)
    assert [r["n"] for r in res] == [20, 20, 20] and all(r["diff"] == -1 for r in res)
    assert all(r["only_a"] == 20 and r["holm"] >= r["p"] for r in res)


def test_pick_balances_fills_and_never_repeats_a_question():
    rows = [{"kind": k, "question_idx": f"{i}", "label": "KHONG_DU" if (i < 4 if k == "đoạn thô" else i < 30) else "DU"}
            for k in ("đoạn thô", "tóm tắt") for i in range(60)]
    out = pick(rows, random.Random(42))
    count = lambda k, lab: sum(r["kind"] == k and r["label"] == lab for r in out)  # noqa: E731
    assert (count("đoạn thô", "KHONG_DU"), count("đoạn thô", "DU")) == (4, 16)
    assert (count("tóm tắt", "KHONG_DU"), count("tóm tắt", "DU")) == (10, 10)
    assert len({r["question_idx"] for r in out}) == 40


def test_pick_four_configs():
    rows = [{"kind": k, "question_idx": f"{i}", "label": "KHONG_DU" if i % 3 == 0 else "DU"}
            for k in ("B2", "A1", "A2", "Full") for i in range(120)]
    out = pick(rows, random.Random(42), ("B2", "A1", "A2", "Full"), 5)
    assert Counter((r["kind"], r["label"]) for r in out) == {(k, lab): 5 for k in ("B2", "A1", "A2", "Full") for lab in ("DU", "KHONG_DU")}
    assert len({r["question_idx"] for r in out}) == 40


def test_pick_uneven_labels_and_wilson():
    rows = [{"kind": "Full", "question_idx": f"{i}", "label": "KHONG_DU" if i % 2 else "DU"} for i in range(200)]
    assert Counter(r["label"] for r in pick(rows, random.Random(42), ("Full",), 40, 12)) == {"KHONG_DU": 40, "DU": 12}
    assert [round(x, 3) for x in wilson(20, 40)] == [0.352, 0.648]
    assert wilson(26, 40)[0] < 0.5 < wilson(27, 40)[0]


def test_score():
    human = [("DU", "KHONG"), ("KHONG_DU", "THIEU"), ("KHONG_DU", "ROI_RAC"), ("DU", "KHONG")]
    rater = [("DU", "KHONG"), ("KHONG_DU", "THIEU"), ("KHONG_DU", "THIEU"), ("KHONG_DU", "THIEU")]
    s = score(human, rater)
    assert s["n"] == 4 and s["dong_y"] == 0.75 and s["kappa"] == 0.5
    assert s["loai"] == (1, 2)  # chỉ tính các mục cả hai cùng KHONG_DU
