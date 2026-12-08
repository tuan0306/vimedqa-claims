"""Sinh notebooks/02_retrieval.ipynb: nhúng code từ repo vào notebook, vì repo private nên Kaggle không clone được.

Chạy lại mỗi khi sửa src/data.py, src/retrieval.py hoặc các script truy xuất:
    python -m scripts.make_notebook_retrieval
"""

import ast
import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "notebooks" / "02_retrieval.ipynb"
EMBEDDED = ("src/data.py", "src/retrieval.py", "scripts/prepare_data.py", "scripts/run_retrieval.py",
            "scripts/eval_retrieval.py")
cells: list[tuple[str, str]] = []


def md(s: str) -> None:
    cells.append(("markdown", s.strip("\n")))


def code(s: str) -> None:
    s = s.strip("\n")
    ast.parse("\n".join("" if l.lstrip().startswith(("!", "%")) else l for l in s.splitlines()))
    cells.append(("code", s))


def embed(rel: str) -> None:
    src = (REPO / rel).read_text(encoding="utf-8")
    ast.parse(src)
    cells.append(("code", f"%%writefile /kaggle/working/{rel}\n" + src))


def main() -> None:
    # Mã băm dữ liệu của nhóm (data/ lấy từ Drive), để notebook dừng nếu dữ liệu sinh lại khác
    hashes = {f: hashlib.sha256((REPO / "data" / f).read_bytes()).hexdigest()
              for f in ("chunks.jsonl", "test_400.jsonl", "val_100.jsonl")}

    md(r"""
# Bước 3: Truy xuất (BM25, bge-m3, RRF, rerank)

Chạy toàn bộ truy xuất cho val 100 và test 400, ghi file dùng chung cho mọi cấu hình sau này.

**Chạy:** Settings → Accelerator **GPU T4** (x1 hay x2 đều được, chỉ dùng 1 GPU), Internet **On** → **Save Version → Save & Run All** (khoảng 20 phút).

**Xong thì:** tải `b3_outputs.zip` ở tab Output của phiên bản, gửi lại kèm bảng độ đo in ở cuối.

Notebook này được sinh bởi `scripts/make_notebook_retrieval.py`; code được chép nguyên từ repo vì repo private nên Kaggle không clone được.
""")
    code(r"""
!pip -q install bm25s
import os
os.environ["XLA_PYTHON_CLIENT_PREALLOCATE"] = "false"  # JAX có sẵn trên Kaggle, mặc định chiếm 75% VRAM
import torch, transformers, sentence_transformers
print("torch", torch.__version__, "| transformers", transformers.__version__, "| sentence-transformers", sentence_transformers.__version__)
print("GPU:", torch.cuda.get_device_name(0))
!mkdir -p /kaggle/working/src /kaggle/working/scripts && touch /kaggle/working/src/__init__.py
%cd /kaggle/working
""")
    md("## Code từ repo")
    for rel in EMBEDDED:
        embed(rel)
    md("## 1. Sinh lại dữ liệu và kiểm tra giống hệt bản của nhóm")
    code("!python -m scripts.prepare_data 2>&1 | tail -5")
    code(f"""
import hashlib
EXPECTED = {json.dumps(hashes, indent=1)}
for f, h in EXPECTED.items():
    got = hashlib.sha256(open(f"data/{{f}}", "rb").read()).hexdigest()
    print(f, "OK" if got == h else "KHÁC")
    assert got == h, f"{{f}} khác bản của nhóm: dừng lại, báo Tuấn"
""")
    md("## 2. Truy xuất (khoảng 15 phút: tải 2 model, mã hóa 29k đoạn, rerank 10k cặp)")
    code(r"""!python -m scripts.run_retrieval 2>&1 | grep -v -E "it/s\]|s/it\]|Batches:" | tail -25""")
    md("## 3. Bảng độ đo")
    code("!python -m scripts.eval_retrieval --split val")
    code("!python -m scripts.eval_retrieval --split test")
    md("## 4. Đóng gói kết quả")
    code(r"""
!cd data && rm -f ../b3_outputs.zip && zip -qr ../b3_outputs.zip runs index retrieved_val.jsonl retrieved_test.jsonl
!ls -la b3_outputs.zip && unzip -l b3_outputs.zip
""")

    nb = {
        "cells": [
            {"cell_type": t, "metadata": {}, "source": s.splitlines(keepends=True), "id": f"cell-{i:02d}",
             **({"execution_count": None, "outputs": []} if t == "code" else {})}
            for i, (t, s) in enumerate(cells)
        ],
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                     "language_info": {"name": "python"}, "accelerator": "GPU"},
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    with OUT.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
    print(f"Đã ghi {len(cells)} ô vào {OUT}")


if __name__ == "__main__":
    main()
