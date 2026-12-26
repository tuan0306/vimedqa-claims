"""Sinh các notebook Kaggle của GĐ6 (docs/giai_doan_6/README.md, mục 3 và 4):

    notebooks/09_contexts.ipynb        khối K (test 400), khối G (multi-hop eval 120), truy xuất 200 câu mới, xếp đoạn ViHERMES
    notebooks/09_contexts_pilot.ipynb  chạy thử: khối K trên 20 câu val, cổng model thứ hai, 14 câu ViHERMES ngoài mẫu
    notebooks/10_fresh.ipynb           khối F, 200 câu mới
    notebooks/11_vihermes.ipynb        khối V
    notebooks/12_model2.ipynb          khối M, model thứ hai trên 200 câu mới (tách riêng vì chạy lâu nhất)

Chạy lại mỗi khi sửa code được nhúng:  python -m scripts.make_notebook_contexts
"""

import hashlib
import json

from scripts.notebook_utils import REPO, Notebook

EMBEDDED = ("src/data.py", "src/llm.py", "src/prompts.py", "src/baselines.py", "src/retrieval.py", "src/hop.py",
            "src/claims/parse.py", "src/claims/graph.py", "src/claims/pipeline.py", "src/contexts.py",
            "scripts/run_retrieval.py", "scripts/run_baseline.py", "scripts/run_claims.py", "scripts/run_contexts.py",
            "scripts/prepare_vihermes.py")
DATA_FILES = ("chunks.jsonl", "val_100.jsonl", "test_400.jsonl", "multihop_final.jsonl", "fresh_200.jsonl",
              "vihermes/chunks.jsonl", "vihermes/vihermes_160.jsonl", "vihermes/candidates.jsonl")
MODEL2 = "hugging-quants/Meta-Llama-3.1-8B-Instruct-AWQ-INT4"

SETUP = r"""
import os
os.environ["JAX_PLATFORMS"] = "cpu"  # JAX có sẵn trên Kaggle giữ CUDA, EngineCore của vLLM không khởi tạo được
os.environ["XLA_PYTHON_CLIENT_PREALLOCATE"] = "false"
!pip -q install "vllm==0.34.0" "nvidia-cutlass-dsl==4.8.0" bm25s
import site
for _p in site.getsitepackages():
    site.addsitedir(_p)  # nạp .pth của cutlass, khỏi phải restart
import cutlass
!mkdir -p /kaggle/working/src/claims /kaggle/working/scripts /kaggle/working/outputs/logs_gd6
!touch /kaggle/working/src/__init__.py /kaggle/working/src/claims/__init__.py /kaggle/working/scripts/__init__.py
%cd /kaggle/working
!nvidia-smi -L
"""

RUNNER = r"""
from concurrent.futures import ThreadPoolExecutor
N_GPU = len(subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout.splitlines())
CONTEXT_CACHE = "outputs/llm_cache_gd6.sqlite"

def run(args, name, gpu=None):
    # Ghi đủ log ra outputs/logs_gd6/<name>.log, in các dòng log chính; lỗi thì in Traceback đầu tiên và dừng notebook
    cmd = ([] if gpu is None else ["env", f"CUDA_VISIBLE_DEVICES={gpu}"]) + ["python", "-m", *args]
    print("$", " ".join(cmd), flush=True)
    log = f"outputs/logs_gd6/{name}.log"
    with open(log, "w", encoding="utf-8") as f:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                                errors="replace")
        for line in proc.stdout:
            f.write(line)
            if " INFO: " in line or " WARNING: " in line or " ERROR: " in line:
                print(f"[{name}]", line, end="", flush=True)
    if proc.wait():
        text = open(log, encoding="utf-8", errors="replace").read()
        i = text.find("Traceback")
        print("=== LỖI GỐC ===\n" + (text[i:i + 6000] if i >= 0 else text[-6000:]))
        raise RuntimeError(f"Lệnh lỗi, đủ log ở {log}")

def together(jobs):
    # jobs: [(args, name)]; mỗi GPU chạy lần lượt phần việc của nó
    with ThreadPoolExecutor(N_GPU) as ex:
        for f in [ex.submit(lambda g: [run(a, n, g) for a, n in jobs[g::N_GPU]], g) for g in range(N_GPU)]:
            f.result()

def contexts(split, extra, name):
    # run_contexts chia câu hỏi cho mọi GPU rồi ghép các phần theo đúng thứ tự câu ban đầu
    together([(["scripts.run_contexts", "--split", split, "--shard", f"{g}/{N_GPU}", *extra], f"{name}_gpu{g}")
              for g in range(N_GPU)])
    if N_GPU == 1:
        return
    for part in sorted(glob.glob("outputs/**/*_s0.jsonl", recursive=True)):
        shards = [[l for l in open(part.replace("_s0.jsonl", f"_s{g}.jsonl"), encoding="utf-8")] for g in range(N_GPU)]
        merged = [shards[i % N_GPU][i // N_GPU] for i in range(sum(map(len, shards)))]
        open(part.replace("_s0.jsonl", ".jsonl"), "w", encoding="utf-8").writelines(merged)
        for g in range(N_GPU):
            os.remove(part.replace("_s0.jsonl", f"_s{g}.jsonl"))
        print("Ghép", part.replace("_s0.jsonl", ".jsonl"), len(merged), "dòng")

def merge_rerank(data_dir):
    parts = [f"{data_dir}/runs/rerank_vihermes_s{g}.jsonl" for g in range(N_GPU)]
    if N_GPU > 1:
        with open(f"{data_dir}/runs/rerank_vihermes.jsonl", "w", encoding="utf-8") as out:
            for q in parts:
                out.write(open(q, encoding="utf-8").read())

def pipeline(jobs):
    # jobs: [(tên, tham số chung của run_claims, cấu hình S9)]. S1-S2 và S4-S9 tự chia cho mọi GPU; S3 mỗi việc một GPU
    for name, a, _ in jobs:
        run(["scripts.run_claims", *a, "--variants", "T", "--steps", "s1", "s2"], f"{name}_s12")
    together([(["scripts.run_claims", *a, "--variants", "T", "--steps", "s3"], f"{name}_s3") for name, a, _ in jobs])
    for name, a, configs in jobs:
        run(["scripts.run_claims", *a, "--variants", "T", "--steps", "s4-s9", "--configs", *configs], f"{name}_s49")
"""

LLAMA = f"""
MODEL2 = "{MODEL2}"
LLAMA = ["--model", MODEL2, "--out-dir", "outputs/llama", "--cache", "outputs/llm_cache_llama.sqlite"]
"""

PILOT = r"""
# 1. Khối K trên 20 câu val: mọi cấu hình
contexts("val", ["--limit", "20", "--cache", CONTEXT_CACHE], "k_val20")

# Truy xuất val trong môi trường mới, so với file dùng chung đã khóa; GPU còn lại xếp đoạn ViHERMES ở bước sau
shutil.copytree("data", "data_check", dirs_exist_ok=True)
together([(["scripts.run_retrieval", "--splits", "val", "--data-dir", "data_check"], "retrieval_val")])
old, new = ({r["question_idx"]: r["chunk_ids"] for r in map(json.loads, open(f"{d}/retrieved_val.jsonl", encoding="utf-8"))}
            for d in ("data", "data_check"))
print("Top-5 val trùng bản đã khóa:", sum(old[q] == new[q] for q in old), "/", len(old))
shutil.rmtree("data_check")

# 2. ViHERMES: 14 câu của các bộ ngoài mẫu, đi hết đường ống. 3. Cổng model thứ hai: 20 câu val, mọi bước LLM
together([(["scripts.prepare_vihermes", "--rerank", "--shard", f"{g}/{N_GPU}"], f"vh_rerank_gpu{g}") for g in range(N_GPU)])
merge_rerank("data/vihermes")
shutil.copytree("data/vihermes", "data/vihermes_pilot", dirs_exist_ok=True)
shutil.copy("data/vihermes/vihermes_pilot.jsonl", "data/vihermes_pilot/vihermes_160.jsonl")
VH = ["--split", "vihermes", "--data-dir", "data/vihermes_pilot"]
pipeline([("vh_pilot", [*VH, "--top", "10", "--out-dir", "outputs/vh_pilot", "--cache", "outputs/vh_pilot/llm_cache.sqlite"],
           ["Full"]),
          ("llama_val20", ["--split", "val", "--limit", "20", *LLAMA], ["Full"])])
V_CONFIGS = ["--no-a2", "--configs", "B2", "B2cut", "TreeCut", "Full"]
contexts("vihermes", ["--data-dir", "data/vihermes_pilot", "--in-dir", "outputs/vh_pilot", "--out-dir", "outputs/vh_pilot",
                      "--cache", "outputs/vh_pilot/llm_cache.sqlite", *V_CONFIGS], "vh_pilot_ctx")
contexts("val", ["--limit", "20", "--graphs-limited", "--in-dir", "outputs/llama", "--model", MODEL2, "--tag=-llama",
                 "--cache", "outputs/llm_cache_llama.sqlite", *V_CONFIGS], "llama_val20_ctx")
"""

KG = r"""
# Truy xuất 200 câu mới (GPU 0) và xếp đoạn ViHERMES (GPU 1): chưa sinh câu trả lời, để kiểm R@5 trước khi chạy khối F
together([(["scripts.run_retrieval", "--splits", "fresh"], "retrieval_fresh"),
          (["scripts.prepare_vihermes", "--rerank"], "vihermes_rerank")])
# Khối K: test 400, bốn cấu hình mới cùng B2, Full sinh lại
contexts("test", ["--configs", "B2", "B2cut", "A1cut", "TreeCut", "LayerCut", "Full", "--cache", CONTEXT_CACHE], "k_test")
# Khối G: multi-hop eval 120, đủ đoạn hai bài
contexts("multihop", ["--configs", "B2cut", "A1", "A1cut", "TreeCut", "LayerCut", "A2", "--cache", CONTEXT_CACHE], "g_multihop")
!mkdir -p outputs/data_gd6/runs outputs/data_gd6/vihermes
!cp data/retrieved_fresh.jsonl outputs/data_gd6/ && cp data/runs/*_fresh.jsonl outputs/data_gd6/runs/
!cp data/vihermes/runs/rerank_vihermes.jsonl outputs/data_gd6/vihermes/
"""

F = r"""
# Khối F trên 200 câu mới: S1-S9, rồi mọi cấu hình của khối K
pipeline([("fresh", ["--split", "fresh", "--out-dir", "outputs/qwen", "--cache", "outputs/llm_cache_fresh.sqlite"], ["A2", "Full"])])
contexts("fresh", ["--in-dir", "outputs/qwen", "--cache", CONTEXT_CACHE], "f_fresh")
"""

M = r"""
# Khối M: model thứ hai làm mọi bước LLM, thư mục và cache riêng
pipeline([("llama_fresh", ["--split", "fresh", *LLAMA], ["Full"])])
contexts("fresh", ["--in-dir", "outputs/llama", "--model", MODEL2, "--tag=-llama", "--no-a2", "--cache",
                   "outputs/llm_cache_llama_ctx.sqlite", "--configs", "B2", "B2cut", "TreeCut", "Full"], "m_fresh")
"""

V = r"""
VH = ["--split", "vihermes", "--data-dir", "data/vihermes"]
pipeline([("vihermes", [*VH, "--top", "10", "--out-dir", "outputs/vihermes", "--cache", "outputs/llm_cache_vihermes.sqlite"],
           ["Full"])])
contexts("vihermes", ["--data-dir", "data/vihermes", "--in-dir", "outputs/vihermes", "--cache", CONTEXT_CACHE, "--no-a2",
                      "--configs", "B2", "B2cut", "TreeCut", "Full"], "v_vihermes")
"""

NOTEBOOKS = {
    "09_contexts_pilot": ("chạy thử khối K, cổng model thứ hai, ViHERMES", PILOT, ()),
    "09_contexts": ("khối K (test 400), khối G (multi-hop eval), truy xuất 200 câu mới", KG, ()),
    "10_fresh": ("khối F trên 200 câu mới", F, ("retrieved_fresh.jsonl",)),
    "11_vihermes": ("khối V, ViHERMES", V, ("vihermes/runs/rerank_vihermes.jsonl",)),
    "12_model2": ("khối M, model thứ hai trên 200 câu mới", M, ("retrieved_fresh.jsonl",)),
}


def build(name: str, title: str, body: str, need: tuple[str, ...]) -> None:
    nb = Notebook()
    hashes = {f: hashlib.sha256((REPO / "data" / f).read_bytes()).hexdigest() for f in DATA_FILES}
    nb.md(f"""
# GĐ6: {title}

Đặc tả và phép so đặt trước: `docs/giai_doan_6/README.md`. Qwen2.5-7B-Instruct-AWQ (và {MODEL2.split('/')[1]} ở khối M), vLLM 0.34.0, greedy.

**Chuẩn bị:** gắn `nddttt/vimedqa-data` và `nddttt/vimedqa-gd6`. **Chạy:** GPU T4 x2, Internet On; chạy được với một GPU. **Xong thì:** tải `gd6_outputs.zip`.

Notebook này được sinh bởi `scripts/make_notebook_contexts.py`.
""")
    nb.code(SETUP)
    nb.md("## Code từ repo")
    for rel in EMBEDDED:
        nb.embed(rel)
    nb.md("## Dữ liệu, kiểm tra giống hệt bản của nhóm")
    nb.code(f"""
import glob, hashlib, json, shutil, subprocess
for marker in ("retrieved_val.jsonl", "fresh_200.jsonl"):  # vimedqa-data rồi vimedqa-gd6
    src = os.path.dirname(glob.glob(f"/kaggle/input/**/{{marker}}", recursive=True)[0])
    shutil.copytree(src, "data", dirs_exist_ok=True)
shutil.copytree("data/graphs", "outputs/graphs", dirs_exist_ok=True)
os.makedirs("docs/giai_doan_3", exist_ok=True)
shutil.copy("data/multihop_split.json", "docs/giai_doan_3/")
for f, h in {json.dumps(hashes, indent=1)}.items():
    assert hashlib.sha256(open(f"data/{{f}}", "rb").read()).hexdigest() == h, f"{{f}} khác bản của nhóm"
for f in {list(need)}:
    assert os.path.exists(f"data/{{f}}"), f"thiếu {{f}} (đầu ra của notebook 09, thêm vào dataset vimedqa-gd6)"
print("Dữ liệu khớp;", sorted(os.listdir("outputs/graphs")))
""")
    nb.code(RUNNER)
    nb.code(LLAMA)
    nb.md("## Chạy")
    nb.code(body)
    nb.md("## Đóng gói (bỏ vector, vì sinh lại được)")
    nb.code(r"""
!rm -f gd6_outputs.zip && cd outputs && zip -qr ../gd6_outputs.zip . -x "*/emb/*" "*-wal" "*-shm" && ls -la ../gd6_outputs.zip && unzip -l ../gd6_outputs.zip | tail -60
""")
    nb.save(REPO / "notebooks" / f"{name}.ipynb")


if __name__ == "__main__":
    for name, (title, body, need) in NOTEBOOKS.items():
        build(name, title, body, need)
