"""Phiếu chấm tay dạng xlsx: sheet "Cham" có danh sách chọn nhãn, sheet "Huong dan" là văn bản hướng dẫn."""

from __future__ import annotations

from pathlib import Path


def write_sheet(path: Path, cols: list[str], rows: list[dict], choices: dict[str, list[str]], guide: str,
                widths: dict[str, int] | None = None) -> None:
    """cols: thứ tự cột; choices: cột người chấm chọn nhãn -> các nhãn. Đọc lại bằng analyze_human_check.read_xlsx."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    wb = Workbook()
    ws = wb.active
    ws.title = "Cham"
    ws.append(cols)
    for r in rows:
        ws.append([r.get(c, "") for c in cols])
    for row in ws.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if cell.row > 1:
                cell.data_type = "s" if cell.value else cell.data_type  # văn bản bắt đầu bằng "=" không thành công thức
    for i, c in enumerate(cols, 1):
        letter = get_column_letter(i)
        ws.column_dimensions[letter].width = (widths or {}).get(c, 16)
        ws.cell(1, i).font = Font(bold=True)
        if c in choices:
            ws.cell(1, i).fill = PatternFill("solid", fgColor="FFF2CC")
            dv = DataValidation(type="list", formula1=f'"{",".join(choices[c])}"', allow_blank=True, showErrorMessage=True)
            dv.add(f"{letter}2:{letter}{len(rows) + 1}")
            ws.add_data_validation(dv)
    ws.freeze_panes = "B2"
    g = wb.create_sheet("Huong dan")
    g.column_dimensions["A"].width = 120
    for line in guide.splitlines():
        g.append([line])
        g.cell(g.max_row, 1).alignment = Alignment(wrap_text=True, vertical="top")
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
