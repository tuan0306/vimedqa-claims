"""Phiếu H1: xlsx đọc lại được, bắt dòng bị sửa hoặc thiếu nhãn, tập sạch và kappa."""

import json

import pytest

from scripts import check_multihop as M
from scripts.sheets import write_sheet

ROWS = [{"id": f"h{i}", "cau_hoi": f"=Câu {i}?", "doan_1": "đoạn\n\nhai dòng", "doan_2": "b", "thuc_the_an": "E",
         "dap_an_mau": "đáp"} for i in (1, 2, 3)]
OK = {"cau_hoi_dat": "DAT", "dap_an_dat": "DAT", "loai_chi_dan": "VI_TRI"}


def test_score_reads_back_and_validates(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(M, "HC", tmp_path)
    (tmp_path / "h1_key.json").write_text(json.dumps({f"h{i}": f"mhf_{i}" for i in (1, 2, 3)}))

    def save(name, rows):
        write_sheet(tmp_path / name, M.COLS, rows, M.CHOICES, M.GUIDE)

    save("h1.xlsx", ROWS)
    save("da_cham/h1.xlsx", [ROWS[0] | OK, ROWS[1] | OK | {"dap_an_dat": "KHONG_DAT"}, ROWS[2] | OK])
    M.score()
    assert json.loads((tmp_path / "multihop_sach.json").read_text()) == ["mhf_1", "mhf_3"]
    save("h1b.xlsx", ROWS[:2])
    save("da_cham/h1b.xlsx", [r | OK for r in ROWS[:2]])
    M.score()
    assert "dap_an_dat    n 2  đồng ý 0.500" in capsys.readouterr().out
    for bad in (ROWS[0], ROWS[0] | OK | {"doan_1": "đã sửa"}):
        save("da_cham/h1.xlsx", [bad, ROWS[1] | OK, ROWS[2] | OK])
        with pytest.raises(AssertionError):
            M.score()
