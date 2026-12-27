"""Khối P của GĐ6(2): chia nhóm, ngưỡng, công thức hiệu chỉnh, và P2 không tạo được khi P1 chưa chấm xong."""

import json
import random

import pytest

from scripts import check_suff_wrong as P
from src.data import write_jsonl


def test_group_threshold_and_gap():
    assert [P.group(*x) for x in ((True, False), (False, True), (True, True), (False, False))] == list("ABCD")
    assert [P.verdict(k) for k in (27, 26, 19, 18)] == ["GIỮ trong Abstract", "CHỈ MÔ TẢ", "CHỈ MÔ TẢ", "BỎ"]
    assert P.wilson(27, 40)[0] > 0.5 > P.wilson(26, 40)[0]
    assert P.adjusted_gap(1, 1) == pytest.approx(49 / 375) and P.adjusted_gap(0.5, 1) == pytest.approx(15.5 / 341.5)


@pytest.fixture
def world(tmp_path, monkeypatch):
    """60 câu test: 45 câu nhóm A, 15 câu nhóm C; tập fresh thêm 10 câu C và 1 câu CLAIMS không đủ."""
    monkeypatch.setattr(P, "OUT", tmp_path)
    monkeypatch.setattr(P, "HC", tmp_path / "hc")
    monkeypatch.setattr(P, "used_before", lambda tag: {"t0"})
    monkeypatch.setattr(P, "DOCS", [])
    for split, full, qs in (("test", "Full-gd6_test", [f"t{i}" for i in range(60)]), ("fresh", "Full_fresh", [f"f{i}" for i in range(11)])):
        wrong = {q for q in qs if q[0] == "t" and int(q[1:]) < 45}
        write_jsonl([{"question_idx": q, "question": f"hỏi {q}", "reference": "đáp", "context": f"ngữ cảnh {q}", "prediction": "trả lời"}
                     for q in qs], tmp_path / f"{full}.jsonl")
        write_jsonl([{"question_idx": q, "label": "DU"} for q in qs], tmp_path / "sufficiency" / f"B2cut_{split}.jsonl")
        write_jsonl([{"question_idx": q, "label": "KHONG_DU" if q == "f10" else "DU"} for q in qs], tmp_path / "sufficiency" / f"Full_{split}.jsonl")
        write_jsonl([{"question_idx": q, "label": "DUNG"} for q in qs], tmp_path / "judge" / f"B2cut_{split}.jsonl")
        write_jsonl([{"question_idx": q, "label": "SAI" if q in wrong else "DUNG"} for q in qs], tmp_path / "judge" / f"{full}.jsonl")
    (tmp_path / "hc" / "da_cham").mkdir(parents=True)
    return tmp_path / "hc"


def fill(hc, tag, value):
    from openpyxl import load_workbook

    wb = load_workbook(hc / f"suff_{tag}.xlsx")
    ws = wb["Cham"]
    head = [c.value for c in ws[1]]
    for row in ws.iter_rows(min_row=2):
        for col, v in value(row[0].value).items():
            row[head.index(col)].value = v
    wb.save(hc / "da_cham" / f"suff_{tag}.xlsx")


def test_p1_then_p2(world, capsys):
    P.make_p1(random.Random(42))
    key = json.loads((world / "suff_key_p1.json").read_text(encoding="utf-8"))
    assert sorted(k["kind"] for k in key.values()) == ["A"] * 40 + ["C"] * 20
    assert not {"t0", "f10"} & {k["question_idx"] for k in key.values()}
    sheet = P.read_xlsx(world / "suff_p1.xlsx")
    assert "cau_tra_loi" not in sheet[0] and len(P.read_xlsx(world / "suff_p1b.xlsx")) == 20
    fill(world, "p1", lambda i: {})
    with pytest.raises(AssertionError, match="nhãn thiếu"):
        P.make_p2(random.Random(42))
    lost = set([i for i, k in key.items() if k["kind"] == "A"][:10])
    fill(world, "p1", lambda i: {"du": "KHONG_DU", "loai": "THIEU"} if i in lost else {"du": "DU"})
    P.make_p2(random.Random(42))
    key2 = json.loads((world / "suff_key_p2.json").read_text(encoding="utf-8"))
    assert sorted(k["kind"] for k in key2.values()) == ["A"] * 30 + ["C"] * 8
    fill(world, "p2", lambda i: {"nhan": "SAI", "vi_sao": "LAN"} if key2[i]["kind"] == "A" else {"nhan": "DUNG"})
    P.score_p2()
    out = capsys.readouterr().out
    assert "xác nhận đủ 30/40" in out and "GIỮ" in out and "không đúng 30/30" in out
