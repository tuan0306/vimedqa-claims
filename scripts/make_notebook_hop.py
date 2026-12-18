"""Sinh notebooks/06_hop.ipynb (CLAIMS-Hop T4 trên Kaggle: chấm reranker cho đoạn ứng viên của bước nhảy).

Chạy lại mỗi khi sửa src/hop.py, scripts/run_hop.py hoặc code được nhúng:
    python -m scripts.make_notebook_hop
"""

from scripts.notebook_utils import REPO, Notebook

OUT = REPO / "notebooks" / "06_hop.ipynb"
EMBEDDED = ("src/data.py", "src/llm.py", "src/prompts.py", "src/baselines.py", "src/retrieval.py", "src/hop.py",
            "src/claims/parse.py", "src/claims/graph.py", "src/claims/pipeline.py", "scripts/run_claims.py",
            "scripts/run_hop.py")


def main() -> None:
    nb = Notebook()
    nb.md(r"""
# CLAIMS-Hop: chấm đoạn ứng viên của bước nhảy thứ hai

Với mỗi câu: thực thể cầu nối lấy từ claim S1 của 5 đoạn B2 → bài ứng viên (keyword khớp, chưa có trong top-5) → chấm mọi đoạn của 10 bài đầu bằng `bge-reranker-v2-m3` với hai truy vấn (câu hỏi; câu hỏi + claim cầu nối). Chọn (M, N, truy vấn) sau đó ở local. Đặc tả: `docs/giai_doan_3/README.md`, mục 3.2.

**Chuẩn bị:** gắn `nddttt/vimedqa-data`, `nddttt/vimedqa-claims-cache` (claim val), `nddttt/vimedqa-hop-inputs` (claim multi-hop; claim test khi có). Không cần vLLM.

**Chạy:** GPU T4, Internet On → Save & Run All. Mỗi tập chạy thử 20 câu rồi chạy đủ. **Xong thì:** tải `hop_outputs.zip`.

Notebook này được sinh bởi `scripts/make_notebook_hop.py`.
""")
    nb.code(r"""
SPLITS = ["val", "multihop"]  # thêm "test" khi đã có question_claims_T_test_k5.jsonl
""")
    nb.code(r"""
!pip -q install bm25s
!mkdir -p /kaggle/working/src/claims /kaggle/working/scripts /kaggle/working/outputs
!touch /kaggle/working/src/__init__.py /kaggle/working/src/claims/__init__.py /kaggle/working/scripts/__init__.py
%cd /kaggle/working
!nvidia-smi -L
""")
    nb.md("## Code từ repo")
    for rel in EMBEDDED:
        nb.embed(rel)
    nb.md("## Chạy")
    nb.code(r"""
import glob, os, shutil, subprocess
src_dir = os.path.dirname(glob.glob("/kaggle/input/**/retrieved_val.jsonl", recursive=True)[0])
shutil.copytree(src_dir, "data", dirs_exist_ok=True)

def qc_file(split):
    found = sorted(glob.glob(f"/kaggle/input/**/question_claims_T_{split}_k5.jsonl", recursive=True))
    assert found, f"Không thấy question_claims_T_{split}_k5.jsonl trong dataset đã gắn"
    return found[0]

for split in SPLITS:
    for limit in (["--limit", "20"], []):  # chạy thử 20 câu rồi chạy đủ
        args = ["python", "-m", "scripts.run_hop", "--split", split, "--qc", qc_file(split), *limit]
        print("$", " ".join(args), flush=True)
        subprocess.run(args, check=True)
""")
    nb.code(r"""
!cd outputs && zip -qr ../hop_outputs.zip hop && ls -la ../hop_outputs.zip && unzip -l ../hop_outputs.zip
""")
    nb.save(OUT)


if __name__ == "__main__":
    main()
