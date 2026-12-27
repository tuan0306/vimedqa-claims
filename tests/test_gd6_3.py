"""GĐ6(3): ứng viên và cách chọn của khối R, phiếu lost2 của khối N, phép so khối Q và R."""

import json

import pytest

from scripts import analyze_gd6 as A
from scripts import analyze_sufficiency, check_sufficiency as C
from scripts.analyze_human_check import read_xlsx
from scripts.prepare_hard import candidates, pick
from scripts.sheets import write_sheet
from src.data import write_jsonl


def qa(i, url, topic="drug", **kw):
    return {"question_idx": f"{topic}_{i}", "question": f"Câu {topic} {i}?", "context": f"ctx {topic} {i}", "topic": topic,
            "article_url": url} | kw


def test_candidates_drop_every_overlap_with_old_questions():
    old = [qa(0, "a")]
    rows = [qa(3, "c"), qa(0, "a"), qa(1, "b", question="câu  DRUG 0?"), qa(2, "a", context="CTX drug 0"), qa(4, "a")]
    assert [r["question_idx"] for r in candidates(rows, old)] == ["drug_3", "drug_4"]


def test_pick_balances_topics_until_one_runs_out():
    rows = [qa(i, f"u{i // 2}") for i in range(20)] + [qa(i, f"b{i}", "body") for i in range(3)]
    s = pick(rows, target=8, min_single=1)
    assert len({r["article_url"] for r in s}) == len(s) == 8
    assert [r["topic"] for r in s] == ["body", "drug"] * 3 + ["drug"] * 2
    assert s == pick(rows[::-1], target=8, min_single=1)
    assert len(pick(rows, target=99, min_single=1)) == 13  # thiếu thì lấy hết, vẫn một câu mỗi bài
    two = pick(rows, target=99, min_single=14)  # ít bài hơn ngưỡng: tối đa hai câu mỗi bài
    assert len(two) == len({r["question_idx"] for r in two}) == 23


@pytest.fixture
def world(tmp_path, monkeypatch):
    """12 câu: 0–5 máy nói mất (0, 1 đã chấm), 6–10 cả hai đủ, 11 cả hai không đủ."""
    for m in (C, analyze_sufficiency):
        monkeypatch.setattr(m, "OUT", tmp_path)
    monkeypatch.setattr(C, "HC", tmp_path / "hc")
    qs = [f"q_{i}" for i in range(12)]
    suff = lambda c, bad: write_jsonl([{"question_idx": q, "label": "KHONG_DU" if i in bad else "DU", "loai": "THIEU" if i in bad else "KHONG"}  # noqa: E731
                                       for i, q in enumerate(qs)], tmp_path / "sufficiency" / f"{c}_test.jsonl")
    suff("B2", {11})
    suff("Full", {*range(6), 11})
    for c, good in (("B2", 11), ("Full", 0)):
        write_jsonl([{"question_idx": q, "label": "DUNG" if i < good or i > 5 else "SAI"} for i, q in enumerate(qs)],
                    tmp_path / "judge" / f"{c}_test.jsonl")
    write_jsonl([{"question_idx": q, "question": f"hỏi {q}", "reference": "đáp", "config": "Full", "context": f"tóm tắt {q}"} for q in qs],
                tmp_path / "Full_test.jsonl")
    for tag, q, du in (("test", "q_0", "DU"), ("lost", "q_1", "KHONG_DU")):
        write_sheet(tmp_path / "hc" / "da_cham" / f"suff_{tag}.xlsx", C.COLS, [{"id": "s01", "du": du}], {}, "")
        (tmp_path / "hc" / f"suff_key_{tag}.json").write_text(json.dumps({"s01": {"file": "Full_test", "question_idx": q}}), encoding="utf-8")
    return tmp_path / "hc"


def test_lost2_sheets_cover_every_ungraded_question_and_score_over_all(world, capsys):
    C.make_lost2(n_du=4)
    key = json.loads((world / "suff_key_lost2.json").read_text(encoding="utf-8"))
    a, b = (read_xlsx(world / f"suff_lost2{p}.xlsx") for p in "ab")
    assert len(a) == len(b) == 4 and [r["id"] for r in a + b] == list(key)
    assert {k["question_idx"] for k in key.values() if k["label"] == "KHONG_DU"} == {"q_2", "q_3", "q_4", "q_5"}
    assert sum(k["label"] == "DU" for k in key.values()) == 4
    assert set(a[0]) == {"id", "cau_hoi", "dap_an_mau", "ngu_canh", "du", "loai", "ly_do"}  # không lộ nhãn máy
    human = {"q_2": "KHONG_DU", "q_3": "KHONG_DU", "q_4": "DU", "q_5": "DU"}
    for p, rows in (("a", a), ("b", b)):
        for r in rows:
            r["du"] = human.get(key[r["id"]]["question_idx"], "DU")
            r["loai"] = "THIEU" if r["du"] == "KHONG_DU" else ""
        write_sheet(world / "da_cham" / f"suff_lost2{p}.xlsx", list(rows[0]), rows, {}, "")
    capsys.readouterr()
    C.report_lost2()
    text = capsys.readouterr().out
    assert "3/6 = 0.500 -> GIỮ L3, L4" in text and "3/11 = 0.273" in text and ": 0/4" in text
    assert "khoảng cách B2 - Full 50.00 điểm: câu máy nói mất 50.00, trong đó người xác nhận 25.00" in text


def test_block_q_pools_600_and_uses_regenerated_full_on_test(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(A, "OUT", tmp_path)
    good = {"Full": 4, "Full-cq": 8, "B2cut-cq": 10}
    for s in ("test", "fresh"):
        for c in ("B2", "B2cut", "A2", "Full", "Full-cq", "B2cut-cq", "A2-cq"):
            rows = [{"question_idx": f"{s}{i}", "label": "DUNG" if i < good.get(c, 6) else "SAI"} for i in range(10)]
            write_jsonl(rows, tmp_path / "judge" / f"{A.file_name('ĐÚNG', c, s)}.jsonl")
            write_jsonl([r | {"label": "DU"} for r in rows], tmp_path / "sufficiency" / f"{c}_{s}.jsonl")
    A.block_q()
    text = capsys.readouterr().out
    q1, q2 = (next(line for line in text.splitlines() if k in line) for k in ("Q1 thêm", "Q2 pipeline"))
    assert "n  20  0.400 -> 0.800" in q1 and "0/8" in q1 and "Holm" in q1 and "0.800 -> 1.000" in q2
    assert text.count("Holm") == 3  # tiêu đề và hai phép của tập gộp
