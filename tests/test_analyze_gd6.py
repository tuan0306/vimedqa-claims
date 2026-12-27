"""Phép so GĐ6: đọc đúng file, đúng chiều, Holm chỉ ở nhóm được hiệu chỉnh, thiếu nhãn thì bỏ qua."""

import pytest

from scripts import analyze_gd6 as A
from src.data import write_jsonl


@pytest.fixture
def out(tmp_path, monkeypatch):
    monkeypatch.setattr(A, "OUT", tmp_path)

    def put(folder, name, labels, prefix):
        write_jsonl([{"question_idx": f"{prefix}{i}", "label": x} for i, x in enumerate(labels)], tmp_path / folder / f"{name}.jsonl")
    return put


def test_file_names():
    assert A.file_name("ĐÚNG", "Full", "test") == "Full-gd6_test" and A.file_name("P(đủ)", "Full", "test") == "Full_test"
    assert A.file_name("ĐÚNG", "A2", "test") == "A2_test" and A.file_name("ĐÚNG", "Full", "fresh") == "Full_fresh"
    assert A.file_name("ĐÚNG", "B2", "multihop_eval") == "B2g_multihop"
    assert A.file_name("P(đủ)", "B2cut", "multihop_eval") == "B2gcut_multihop_eval"


def test_table_pools_splits_and_rows_have_direction(out, capsys):
    for split, prefix in (("test", "t"), ("fresh", "f")):
        for c in ("A", "B"):
            good = c == "A"
            out("sufficiency", f"{c}_{split}", ["DU" if good else "KHONG_DU"] * 8 + ["DU"] * 2, prefix)
            out("judge", f"{c}_{split}", ["MOT_PHAN" if good else "DUNG"] * 10, prefix)
    t = A.table(("test", "fresh"), ("A", "B"))
    ids = list(t["P(đủ)", "A"])
    s, j = A.rows(t, [("x", "P(đủ)", "A", "B"), ("y", "ĐÚNG", "A", "B")], ids, corrected=True)
    assert len(ids) == 20 and (s["pa"], s["pb"]) == (1.0, 0.2) and (s["only_a"], s["only_b"]) == (16, 0)
    assert s["diff"] == pytest.approx(-0.8) and j["diff"] == 1.0 and s["holm"] >= s["p"]
    assert "holm" not in A.rows(t, [("x", "P(đủ)", "A", "B")], ids)[0]
    assert A.table(("test",), ("A", "C")) is None and "chưa đủ nhãn" in capsys.readouterr().out


def test_evidence_first():
    assert A.evidence_first(["b", "a", "x"], ["a", "b"])
    assert not A.evidence_first(["a", "x", "b"], ["a", "b"]) and not A.evidence_first(["a", "x"], ["a", "b"])
