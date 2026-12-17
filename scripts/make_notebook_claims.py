"""Sinh notebooks/04_claims.ipynb (CLAIMS S1–S9 trên Kaggle).

Chạy lại mỗi khi sửa src/prompts.py, src/llm.py, src/claims/ hoặc scripts/run_claims.py:
    python -m scripts.make_notebook_claims
"""

import hashlib
import json

from scripts.notebook_utils import REPO, Notebook

OUT = REPO / "notebooks" / "04_claims.ipynb"
EMBEDDED = ("src/data.py", "src/llm.py", "src/prompts.py", "src/baselines.py", "src/claims/parse.py",
            "src/claims/graph.py", "src/claims/pipeline.py", "scripts/run_claims.py")
DATA_FILES = ("chunks.jsonl", "val_100.jsonl", "test_400.jsonl", "retrieved_val.jsonl", "retrieved_test.jsonl",
              "runs/rerank_val.jsonl", "runs/rerank_test.jsonl")


def main() -> None:
    nb = Notebook()
    hashes = {f: hashlib.sha256((REPO / "data" / f).read_bytes()).hexdigest() for f in DATA_FILES}

    nb.md(r"""
# CLAIMS S1–S9: claim, triple, đồ thị, tóm tắt theo tầng, câu trả lời

S1 tách claim theo đoạn (Prompt 1 + một lượt Prompt 2, cả bản T và không-T), S2 tách triple theo claim (Prompt 6 → 6A → 6B → luật cuối), S3 tính vector bge-m3 cho claim và thực thể, điểm reranker claim–câu hỏi. S4–S9: đồ thị theo câu hỏi, tóm tắt thử và chọn claim of interest, tóm tắt theo tầng (nén KMeans khi quá 2.000 token), tóm tắt phẳng A2, rồi trả lời cho A1, A2, Full, H. Đặc tả: `docs/giai_doan_2/README.md`.

**Chuẩn bị:** gắn Kaggle Dataset `nddttt/vimedqa-data` (Add Input). Nếu có `llm_cache.sqlite` hay thư mục `claims/` của lần chạy trước trong một dataset đã gắn thì notebook dùng lại.

**Chạy:** Accelerator **GPU T4 x2**, Internet **On** → **Save Version → Save & Run All**. Mặc định: 20 câu val (seed 42, cùng 20 câu với `run_baseline --limit 20`), top-5 và top-10, cả hai bản prompt. Đây là lượt cho mốc 17/12.

**Nhiều GPU:** S1, S2 tự dùng mọi GPU thấy được (`--gpus auto`): mỗi GPU một tiến trình vLLM, chia đoạn (S1) hoặc claim (S2), cùng ghi vào một cache; tiến trình chính đọc lại cache để ghi kết quả. S3 nhỏ, chạy một GPU. S4–S9 chia câu hỏi: mỗi GPU một worker chạy vLLM cùng bge-m3 và reranker trên chính GPU đó.

**Xong thì:** tải `claims_outputs.zip` ở tab Output. **Nếu lỗi:** ô lỗi in đoạn `Traceback` đầu tiên; đủ log ở `outputs/*.log`.

Notebook này được sinh bởi `scripts/make_notebook_claims.py`.
""")
    nb.code(r"""
SPLIT = "val"
LIMIT = 20          # None: chạy đủ tập
TOPS = [5, 10]      # 10: đoạn của Full-10 (top-10 chứa top-5, phần chung dùng lại cache)
VARIANTS = ["T", "noT"]  # noT chỉ chạy trên val (ablation)
# S4–S9: (top, bản prompt, cách xếp claim of interest, cấu hình). trial: bài báo (Full, H); s3: theo điểm S3 (Full-q, H-q).
# Full-noT là ablation T (chỉ val); top-10 chỉ chạy Full (Full-10)
S49_RUNS = [(5, "T", "trial", ["A1", "A2", "Full", "H"]), (5, "T", "s3", ["Full", "H"]),
            (5, "noT", "trial", ["Full"]), (10, "T", "trial", ["Full"])]
RUN_S12 = True      # False: bỏ qua S1–S2, dùng claims/ và cache đã gắn từ dataset
RUN_S3 = True       # False: bỏ qua S3, dùng question_claims_* và vector đã gắn từ dataset
""")
    nb.code(r"""
import os
os.environ["JAX_PLATFORMS"] = "cpu"  # JAX có sẵn chiếm VRAM, làm reranker hết bộ nhớ
os.environ["XLA_PYTHON_CLIENT_PREALLOCATE"] = "false"
!pip -q install "vllm==0.34.0" "nvidia-cutlass-dsl==4.8.0"
import site
for _p in site.getsitepackages():
    site.addsitedir(_p)  # nạp .pth của cutlass, khỏi phải restart
import cutlass
!mkdir -p /kaggle/working/src/claims /kaggle/working/scripts /kaggle/working/outputs
!touch /kaggle/working/src/__init__.py /kaggle/working/src/claims/__init__.py /kaggle/working/scripts/__init__.py  # file rỗng: %%writefile không nhận ô rỗng
%cd /kaggle/working
!nvidia-smi -L
""")
    nb.md("## Code từ repo")
    for rel in EMBEDDED:
        nb.embed(rel)
    nb.md("## 1. Chép dữ liệu từ Kaggle Dataset và kiểm tra giống hệt bản của nhóm")
    nb.code(f"""
import glob, hashlib, json, re, shutil, subprocess
src_dir = os.path.dirname(glob.glob("/kaggle/input/**/retrieved_val.jsonl", recursive=True)[0])
print("Dữ liệu ở", src_dir)
shutil.copytree(src_dir, "data", dirs_exist_ok=True)
EXPECTED = {json.dumps(hashes, indent=1)}
for f, h in EXPECTED.items():
    got = hashlib.sha256(open(f"data/{{f}}", "rb").read()).hexdigest()
    print(f, "OK" if got == h else "KHÁC")
    assert got == h, f"{{f}} khác bản của nhóm: dừng lại, báo Tuấn"
old_cache = glob.glob("/kaggle/input/**/llm_cache.sqlite", recursive=True)
if old_cache:
    shutil.copy(old_cache[0], "outputs/llm_cache.sqlite")
    print("Dùng lại cache", old_cache[0])
old_claims = glob.glob("/kaggle/input/**/claims/triples.jsonl", recursive=True)
if old_claims:
    shutil.copytree(os.path.dirname(old_claims[0]), "outputs/claims", dirs_exist_ok=True)
    print("Dùng lại claim, triple, vector của lần trước ở", os.path.dirname(old_claims[0]))
""")
    nb.code(r"""
PROGRESS = re.compile(r"it/s\]|s/it\]|\d+/\d+ \[")

def run(args, log):
    # Chạy một lệnh, ghi đủ log ra file và in ngay các dòng log (trừ thanh tiến độ) để xem được lúc đang chạy;
    # lỗi thì in Traceback đầu tiên và dừng notebook. Log của worker nhiều GPU nằm ở outputs/claims/workers/.
    print("$", " ".join(args), flush=True)
    with open(log, "w", encoding="utf-8") as f:
        proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                                errors="replace")
        for line in proc.stdout:
            f.write(line)
            if " INFO: " in line or " WARNING: " in line or " ERROR: " in line:
                print(line, end="", flush=True)
        rc = proc.wait()
    lines = [l for l in open(log, encoding="utf-8", errors="replace") if not PROGRESS.search(l)]
    if rc:
        text = "".join(lines)
        i = text.find("Traceback")
        print("=== LỖI GỐC ===\n" + (text[i:i + 6000] if i >= 0 else text[-6000:]))
        raise RuntimeError(f"Lệnh lỗi (mã {rc}), đủ log ở {log}")

def args_for(top, steps, variants=VARIANTS):
    a = ["python", "-m", "scripts.run_claims", "--split", SPLIT, "--top", str(top), "--steps", *steps,
         "--variants", *variants]
    return a + (["--limit", str(LIMIT)] if LIMIT else [])

suffix = f"_n{LIMIT}" if LIMIT else ""  # cùng quy ước tên file với run_claims.py

def variants_for(top):  # S1–S3 chỉ cho bản prompt mà S4–S9 của top này dùng (v11 tách thừa noT cho top-10)
    return [v for v in VARIANTS if any(t == top and var == v for t, var, _, _ in S49_RUNS)]
""")
    nb.md("## 2. S1–S2 (vLLM): tách claim và triple")
    nb.code(r"""
for top in TOPS if RUN_S12 else []:
    run(args_for(top, ["s1", "s2"], variants_for(top)), f"outputs/run_s12_{SPLIT}_k{top}{suffix}.log")
""")
    nb.md("## 3. S3 (bge-m3, reranker): tiến trình riêng, sau khi vLLM đã giải phóng GPU")
    nb.code(r"""
for top in TOPS if RUN_S3 else []:
    run(args_for(top, ["s3"], variants_for(top)), f"outputs/run_s3_{SPLIT}_k{top}{suffix}.log")
""")
    nb.md("## 4. S4–S9 (vLLM + bge-m3 + reranker): đồ thị, tóm tắt, câu trả lời")
    nb.code(r"""
for top, variant, rank, configs in S49_RUNS:
    if variant in VARIANTS and top in TOPS:
        run(args_for(top, ["s4-s9"], [variant]) + ["--configs", *configs, "--coi-rank", rank],
            f"outputs/run_s49_{SPLIT}_k{top}_{variant}_{rank}{suffix}.log")
""")
    nb.md("## 5. Xem nhanh kết quả")
    nb.code(r"""
for top in TOPS:
    path = f"outputs/claims/report_{SPLIT}_k{top}{suffix}.json"
    print(path)
    print(json.dumps(json.load(open(path, encoding="utf-8")), ensure_ascii=False, indent=1))
""")
    nb.code(r"""
claims = {v: {r["chunk_id"]: r for r in map(json.loads, open(f"outputs/claims/claims_{v}.jsonl", encoding="utf-8"))}
          for v in VARIANTS}
triples = {r["claim"]: r for r in map(json.loads, open("outputs/claims/triples.jsonl", encoding="utf-8"))}
qc = [json.loads(l) for l in open(f"outputs/claims/question_claims_{VARIANTS[0]}_{SPLIT}_k{TOPS[0]}{suffix}.jsonl", encoding="utf-8")]
for row in qc[:2]:
    cid = row["chunk_ids"][0]
    print("Câu hỏi:", row["question"], "| đoạn top-1:", cid)
    for v in VARIANTS:
        print(f"  [{v}] {len(claims[v][cid]['claims'])} claim")
        for t in claims[v][cid]["claims"][:8]:
            tr = triples[t]
            print(f"    - {t}\n        ({tr['subject']} | {tr['predicate']} | {tr['object']}) [{tr['source']}]")
    best = sorted(row["claims"], key=lambda c: -c["score"])[:3]
    print("  Claim điểm reranker cao nhất:", *[f"{c['score']:.3f} {c['text']}" for c in best], sep="\n    ")
    print()
""")
    nb.code(r"""
import glob
for path in sorted(glob.glob(f"outputs/graphs/Full*_{SPLIT}{suffix}.jsonl")):
    recs = [json.loads(l) for l in open(path, encoding="utf-8")]
    print(path)
    for r in recs[:2]:
        print("  ", r["question_idx"], "| claim of interest:", r["claims_of_interest"], "| nén:", r["compressed"])
        for k in r["claims_of_interest"][:2]:
            print("     tầng:", r["layers"][k], "\n     tóm tắt:", r["summaries"][k][:300])
for path in sorted(glob.glob(f"outputs/Full*_{SPLIT}{suffix}.jsonl")):
    for r in [json.loads(l) for l in open(path, encoding="utf-8")][:2]:
        print("\n" + path, "\nCâu hỏi:", r["question"], "\nĐáp án mẫu:", r["reference"], "\nTrả lời:", r["prediction"])
""")
    nb.md("## 6. Đóng gói kết quả")
    nb.code(r"""
!rm -f claims_outputs.zip && cd outputs && zip -qr ../claims_outputs.zip claims graphs *.jsonl *.log llm_cache.sqlite
!ls -la claims_outputs.zip && unzip -l claims_outputs.zip | tail -25
""")
    nb.save(OUT)


if __name__ == "__main__":
    main()
