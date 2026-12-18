"""Sinh notebooks/08_bertscore.ipynb: BERTScore F1 (xlm-roberta-large) cho mọi file câu trả lời, chia 2 GPU.

    python -m scripts.make_notebook_bertscore

Đầu vào: dataset Kaggle `nddttt/vimedqa-answers` (outputs/*.jsonl, bỏ _n20). Đầu ra: bertscore_outputs.zip chứa
outputs/metrics/bertscore_<file>.json; chép về outputs/metrics/ rồi chạy `python -m scripts.run_metrics`.
"""

from __future__ import annotations

from scripts.notebook_utils import REPO, Notebook

OUT = REPO / "notebooks" / "08_bertscore.ipynb"


def main() -> None:
    nb = Notebook()
    nb.md(r"""
# BERTScore cho mọi cấu hình

BERTScore F1 thô với `xlm-roberta-large` (`src/evaluate.py::bertscore_f1`), đúng độ đo bài ViMedAQA dùng. Chia các file câu trả lời cho mọi GPU (`scripts/run_metrics.py --bertscore --shard i/n`).

**Chuẩn bị:** gắn `nddttt/vimedqa-answers`. **Chạy:** GPU T4 x2, Internet On. **Xong thì:** tải `bertscore_outputs.zip`.

Notebook này được sinh bởi `scripts/make_notebook_bertscore.py`.
""")
    nb.code(r"""
import os
os.environ["JAX_PLATFORMS"] = "cpu"  # JAX có sẵn trên Kaggle giữ CUDA
!pip -q install bert-score rouge-score bm25s
!mkdir -p /kaggle/working/src /kaggle/working/scripts /kaggle/working/outputs/metrics
!touch /kaggle/working/src/__init__.py /kaggle/working/scripts/__init__.py
%cd /kaggle/working
!nvidia-smi -L
""")
    nb.md("## Code từ repo")
    for rel in ("src/data.py", "src/retrieval.py", "src/evaluate.py", "scripts/run_metrics.py"):
        nb.embed(rel)
    nb.md("## Chạy")
    nb.code(r"""
import glob, shutil, subprocess
from concurrent.futures import ThreadPoolExecutor
for f in glob.glob("/kaggle/input/**/*.jsonl", recursive=True):
    shutil.copy(f, "outputs/")
print(len(glob.glob("outputs/*.jsonl")), "file câu trả lời")
n_gpu = len(subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout.splitlines())

def run(g):
    a = ["env", f"CUDA_VISIBLE_DEVICES={g}", "python", "-m", "scripts.run_metrics", "--bertscore", "--shard", f"{g}/{n_gpu}"]
    print("$", " ".join(a), flush=True)
    subprocess.run(a, check=True)

with ThreadPoolExecutor(n_gpu) as ex:
    for f in [ex.submit(run, g) for g in range(n_gpu)]:
        f.result()
""")
    nb.code(r"""
!cd outputs && zip -q ../bertscore_outputs.zip metrics/bertscore_*.json && unzip -l ../bertscore_outputs.zip | tail -3
""")
    nb.save(OUT)


if __name__ == "__main__":
    main()
