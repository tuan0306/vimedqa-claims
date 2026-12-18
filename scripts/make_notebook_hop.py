"""Sinh notebooks/06_hop.ipynb (CLAIMS-Hop T4: chấm reranker cho đoạn ứng viên của bước nhảy) và
notebooks/07_hop_answers.ipynb (sinh câu trả lời B2, B2+S, B2+hop, B2+hop+S bằng vLLM, chia 2 GPU).

Chạy lại mỗi khi sửa src/hop.py, scripts/run_hop.py hoặc code được nhúng:
    python -m scripts.make_notebook_hop
"""

from scripts.notebook_utils import REPO, Notebook

OUT = REPO / "notebooks" / "06_hop.ipynb"
OUT_ANSWERS = REPO / "notebooks" / "07_hop_answers.ipynb"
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
SPLITS = ["test"]  # v1 (18/12) đã chạy val, multihop; v2: test cho eval GĐ3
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

from concurrent.futures import ThreadPoolExecutor

def run(split, gpu, extra=()):
    args = ["env", f"CUDA_VISIBLE_DEVICES={gpu}", "python", "-m", "scripts.run_hop", "--split", split,
            "--qc", qc_file(split), *extra]
    print("$", " ".join(args), flush=True)
    subprocess.run(args, check=True)

run(SPLITS[0], 0, ["--limit", "20"])  # chạy thử 20 câu
n_gpu = len(subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout.splitlines())
for split in SPLITS:  # lượt chính: mỗi tập chia thành n_gpu phần, mỗi GPU một phần, rồi ghép lại
    with ThreadPoolExecutor(n_gpu) as ex:
        for f in [ex.submit(run, split, g, ["--shard", f"{g}/{n_gpu}"]) for g in range(n_gpu)]:
            f.result()
    parts = [f"outputs/hop/hop_{split}_s{g}.jsonl" for g in range(n_gpu)] if n_gpu > 1 else []
    if parts:
        with open(f"outputs/hop/hop_{split}.jsonl", "w", encoding="utf-8") as out:
            for part in parts:
                out.write(open(part, encoding="utf-8").read())
    print(split, sum(1 for _ in open(f"outputs/hop/hop_{split}.jsonl", encoding="utf-8")), "dòng")
""")
    nb.code(r"""
!cd outputs && zip -qr ../hop_outputs.zip hop && ls -la ../hop_outputs.zip && unzip -l ../hop_outputs.zip
""")
    nb.save(OUT)


def answers() -> None:
    nb = Notebook()
    nb.md(r"""
# CLAIMS-Hop: sinh câu trả lời (B2, B2+S, B2+hop, B2+hop+S)

Cùng prompt trả lời, Qwen2.5-7B-Instruct-AWQ, vLLM 0.34.0, greedy; B2 sinh lại trong cùng lượt để mọi so sánh cùng phiên bản vLLM. Đoạn bước nhảy chọn từ `outputs/hop/hop_<split>.jsonl` (notebook 06) theo (M, N, truy vấn); tóm tắt lấy từ file đồ thị Full. Đặc tả: `docs/giai_doan_3/README.md`, mục 3.

**Chuẩn bị:** gắn `nddttt/vimedqa-data`, `nddttt/vimedqa-hop-inputs` (file hop, file đồ thị Full, `multihop_split.json`), `nddttt/vimedqa-hop-test` (đồ thị Full test) và output kernel `nddttt/vimedqa-06-hop` (hop_test). **Chạy:** GPU T4 x2, Internet On. Chạy thử 20 câu một cấu hình trước, rồi mọi lượt chia cho 2 GPU. **Xong thì:** tải `hop_answers.zip`.

Notebook này được sinh bởi `scripts/make_notebook_hop.py`.
""")
    nb.code(r"""
# (tập, tập con trong multihop_split.json hoặc None, cấu hình, tag, (M, N, truy vấn) hoặc None)
# v4 (18/12) đã chạy dev: val 100 + multi-hop dev 60, các lưới M5N2 / M10N3, B2+S.
# v5: tập đánh giá, chạy MỘT lần với cấu hình đã chốt ở experiment_plan.md (Chốt GĐ3, 18/12): Ours = B2+hop M10 N3 q,
# phụ = B2+hop+S M10 N3, mốc B2 sinh lại cùng lượt. Thứ tự để 2 GPU chia tải gần đều (jobs[g::2]).
M10N3 = (10, 3, "q")
RUNS = [
    ("test", None, ["B2+hop"], "-m10n3", M10N3),
    ("test", None, ["B2+hop+S"], "-m10n3", M10N3),
    ("test", None, ["B2"], "-gd3", None),
    ("multihop", "eval", ["B2+hop", "B2+hop+S"], "-m10n3", M10N3),
    ("multihop", "eval", ["B2"], "-gd3", None),
]
CACHE = "outputs/llm_cache_gd3.sqlite"
""")
    nb.code(r"""
import os
os.environ["JAX_PLATFORMS"] = "cpu"  # JAX có sẵn trên Kaggle giữ CUDA, EngineCore của vLLM không khởi tạo được (lỗi v3)
os.environ["XLA_PYTHON_CLIENT_PREALLOCATE"] = "false"
!pip -q install "vllm==0.34.0" "nvidia-cutlass-dsl==4.8.0" bm25s
import site
for _p in site.getsitepackages():
    site.addsitedir(_p)
import cutlass
!mkdir -p /kaggle/working/src/claims /kaggle/working/scripts /kaggle/working/outputs/hop /kaggle/working/outputs/graphs
!touch /kaggle/working/src/__init__.py /kaggle/working/src/claims/__init__.py /kaggle/working/scripts/__init__.py
%cd /kaggle/working
!nvidia-smi -L
""")
    nb.md("## Code từ repo")
    for rel in ("src/data.py", "src/llm.py", "src/prompts.py", "src/baselines.py", "src/retrieval.py", "src/hop.py", "src/claims/parse.py",
                "scripts/run_baseline.py"):
        nb.embed(rel)
    nb.md("## Dữ liệu")
    nb.code(r"""
import glob, os, shutil, subprocess
from concurrent.futures import ThreadPoolExecutor
src_dir = os.path.dirname(glob.glob("/kaggle/input/**/retrieved_val.jsonl", recursive=True)[0])
shutil.copytree(src_dir, "data", dirs_exist_ok=True)
for f in glob.glob("/kaggle/input/**/hop_*.jsonl", recursive=True):
    shutil.copy(f, "outputs/hop/")
for f in glob.glob("/kaggle/input/**/Full_*.jsonl", recursive=True):
    shutil.copy(f, "outputs/graphs/")
os.makedirs("docs/giai_doan_3", exist_ok=True)
shutil.copy(glob.glob("/kaggle/input/**/multihop_split.json", recursive=True)[0], "docs/giai_doan_3/")
print(sorted(os.listdir("outputs/hop")), sorted(os.listdir("outputs/graphs")))
""")
    nb.md("## Chạy")
    nb.code(r"""
def cmd(split, subset, configs, tag, hop, gpu, limit=None):
    a = ["env", f"CUDA_VISIBLE_DEVICES={gpu}", "python", "-m", "scripts.run_baseline", "--split", split,
         "--cache", CACHE, "--configs", *configs, f"--tag={tag}"]
    if subset:
        a += ["--subset", f"docs/giai_doan_3/multihop_split.json:{subset}"]
    if hop:
        a += ["--hop-file", f"outputs/hop/hop_{split}.jsonl", "--hop-m", str(hop[0]), "--hop-n", str(hop[1]),
              "--hop-query", hop[2]]
    if any(c.endswith("+S") for c in configs):
        a += ["--summaries", f"outputs/graphs/Full_{split}.jsonl"]
    return a + (["--limit", str(limit)] if limit else [])

def run(a):
    print("$", " ".join(a), flush=True)
    subprocess.run(a, check=True)

run(cmd("test", None, ["B2+hop+S"], "-m10n3", M10N3, 0, limit=20))  # chạy thử
n_gpu = len(subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout.splitlines())
groups = [RUNS[i::n_gpu] for i in range(n_gpu)]
with ThreadPoolExecutor(n_gpu) as ex:
    for f in [ex.submit(lambda g, jobs: [run(cmd(*j, gpu=g)) for j in jobs], g, jobs) for g, jobs in enumerate(groups)]:
        f.result()
""")
    nb.code(r"""
!cd outputs && zip -q ../hop_answers.zip B2*.jsonl *.sqlite && ls -la ../hop_answers.zip && unzip -l ../hop_answers.zip
""")
    nb.save(OUT_ANSWERS)


if __name__ == "__main__":
    main()
    answers()
