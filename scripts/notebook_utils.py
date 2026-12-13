"""Dựng notebook Kaggle: nhúng code từ repo vào ô %%writefile, vì repo private nên Kaggle không clone được."""

import ast
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


class Notebook:
    def __init__(self) -> None:
        self.cells: list[tuple[str, str]] = []

    def md(self, s: str) -> None:
        self.cells.append(("markdown", s.strip("\n")))

    def code(self, s: str) -> None:
        s = s.strip("\n")
        ast.parse("\n".join("" if l.lstrip().startswith(("!", "%")) else l for l in s.splitlines()))
        self.cells.append(("code", s))

    def embed(self, rel: str) -> None:
        src = (REPO / rel).read_text(encoding="utf-8")
        ast.parse(src)
        self.cells.append(("code", f"%%writefile /kaggle/working/{rel}\n" + src))

    def save(self, out: Path) -> None:
        nb = {
            "cells": [
                {"cell_type": t, "metadata": {}, "source": s.splitlines(keepends=True), "id": f"cell-{i:02d}",
                 **({"execution_count": None, "outputs": []} if t == "code" else {})}
                for i, (t, s) in enumerate(self.cells)
            ],
            "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                         "language_info": {"name": "python"}, "accelerator": "GPU"},
            "nbformat": 4,
            "nbformat_minor": 5,
        }
        with out.open("w", encoding="utf-8", newline="\n") as f:
            json.dump(nb, f, ensure_ascii=False, indent=1)
        print(f"Đã ghi {len(self.cells)} ô vào {out}")
