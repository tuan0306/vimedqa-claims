import zipfile

import pytest

from scripts.analyze_human_check import agreement, read_xlsx

_NS = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'


def test_read_xlsx_shared_inline_and_empty_rows(tmp_path):
    p = tmp_path / "a.xlsx"
    with zipfile.ZipFile(p, "w") as z:
        z.writestr("xl/sharedStrings.xml", f'<sst {_NS}><si><t>id</t></si><si><t>nhan</t></si>'
                   f'<si><r><t>Câu </t></r><r><t>một</t></r></si></sst>')
        z.writestr("xl/worksheets/sheet1.xml", f'<worksheet {_NS}><sheetData>'
                   '<row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c><c r="C1" t="s"><v>2</v></c></row>'
                   '<row r="2"><c r="A2" t="inlineStr"><is><t> d001 </t></is></c><c r="C2"><v>3</v></c></row>'
                   '<row r="3"></row></sheetData></worksheet>')
    assert read_xlsx(p) == [{"id": "d001", "nhan": "", "Câu một": "3"}]


def test_agreement_binary_collapses_partial_and_wrong():
    a = agreement(["DUNG", "MOT_PHAN", "SAI", "DUNG"], ["DUNG", "SAI", "SAI", "MOT_PHAN"])
    assert a["dong_y"] == 0.5 and a["dong_y_nhi_phan"] == 0.75
    assert a["dung_nguoi"] == 0.5 and a["dung_judge"] == 0.25
    assert a["kappa_nhi_phan"] == pytest.approx(0.5)
