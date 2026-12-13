"""Sinh notebooks/03_baseline.ipynb (bước 5: B0, B1, B2, B2-10, Bstar trên Kaggle).

Chạy lại mỗi khi sửa src/prompts.py, src/baselines.py, src/llm.py hoặc scripts/run_baseline.py:
    python -m scripts.make_notebook_baseline
"""

import hashlib
import json

from scripts.notebook_utils import REPO, Notebook

OUT = REPO / "notebooks" / "03_baseline.ipynb"
EMBEDDED = ("src/data.py", "src/llm.py", "src/prompts.py", "src/baselines.py", "scripts/run_baseline.py")
DATA_FILES = ("chunks.jsonl", "val_100.jsonl", "test_400.jsonl", "retrieved_val.jsonl", "retrieved_test.jsonl",
              "runs/rrf_val.jsonl", "runs/rrf_test.jsonl", "runs/rerank_val.jsonl", "runs/rerank_test.jsonl")


def main() -> None:
    nb = Notebook()
    hashes = {f: hashlib.sha256((REPO / "data" / f).read_bytes()).hexdigest() for f in DATA_FILES}

    nb.md(r"""
# Bước 5: Baseline B0, B1, B2, B2-10, Bstar

Sinh câu trả lời bằng Qwen2.5-7B-Instruct-AWQ (vLLM, greedy) cho 5 cấu hình, cùng một prompt trả lời, chỉ khác ngữ cảnh.

**Chuẩn bị:** thêm Kaggle Dataset dữ liệu của nhóm vào notebook (Add Input). Dataset phải có `chunks.jsonl`, `val_100.jsonl`, `test_400.jsonl`, `retrieved_*.jsonl` và thư mục `runs/` (giải nén từ `b3_retrieval.zip` trên Drive). Nếu có `llm_cache.sqlite` của lần chạy trước trong dataset thì notebook dùng lại.

**Chạy:** Settings → Accelerator **GPU T4** (chỉ dùng 1 GPU), Internet **On** → **Save Version → Save & Run All**. Mặc định chỉ chạy val (chạy thử 20 câu rồi đủ 100 câu, khoảng 10 phút). Chỉ đặt `RUN_TEST = True` **sau khi đã chốt prompt trên val**.

**Xong thì:** tải `b5_outputs.zip` ở tab Output. **Nếu lỗi:** đủ log nằm ở `outputs/run_val_n20.log`, `outputs/run_val.log`; tìm dòng `Traceback` hoặc `ERROR` đầu tiên.

Notebook này được sinh bởi `scripts/make_notebook_baseline.py`.
""")
    nb.code(r"""
RUN_TEST = False  # chỉ bật sau khi chốt prompt trên val
""")
    nb.code(r"""
!pip -q install "vllm==0.34.0" "nvidia-cutlass-dsl==4.8.0"
import site
for _p in site.getsitepackages():
    site.addsitedir(_p)  # nạp .pth của cutlass, khỏi phải restart
import cutlass
!mkdir -p /kaggle/working/src /kaggle/working/scripts /kaggle/working/outputs
!touch /kaggle/working/src/__init__.py /kaggle/working/scripts/__init__.py
%cd /kaggle/working
""")
    nb.md("## Code từ repo")
    for rel in EMBEDDED:
        nb.embed(rel)
    nb.md("## 1. Chép dữ liệu từ Kaggle Dataset và kiểm tra giống hệt bản của nhóm")
    nb.code(f"""
import glob, hashlib, os, shutil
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
""")
    nb.md("## 2. Chạy thử 20 câu val")
    nb.code(r"""!python -m scripts.run_baseline --split val --limit 20 > outputs/run_val_n20.log 2>&1; grep -v -E "it/s\]|s/it\]" outputs/run_val_n20.log | tail -40; grep -q EngineDeadError outputs/run_val_n20.log && (echo "=== LỖI GỐC ==="; grep -n -m1 -A60 -E "Traceback|ERROR" outputs/run_val_n20.log)""")
    nb.code(r"""
import json
rows = {c: [json.loads(l) for l in open(f"outputs/{c}_val_n20.jsonl", encoding="utf-8")] for c in ("B0", "B2", "Bstar")}
for i in range(3):
    print("Hỏi:", rows["B0"][i]["question"])
    print("Mẫu:", rows["B0"][i]["reference"])
    for c, r in rows.items():
        print(f"  {c}:", r[i]["prediction"])
    print()
""")
    nb.md("## 3. Đủ val 100 (dùng lại 20 câu đã có trong cache)")
    nb.code(r"""!python -m scripts.run_baseline --split val > outputs/run_val.log 2>&1; grep -v -E "it/s\]|s/it\]" outputs/run_val.log | tail -40; grep -q EngineDeadError outputs/run_val.log && (echo "=== LỖI GỐC ==="; grep -n -m1 -A60 -E "Traceback|ERROR" outputs/run_val.log)""")
    nb.code(r"""
import glob, json
from src.llm import CJK_TEXT as CJK
bad = [(f, r["question_idx"]) for f in sorted(glob.glob("outputs/*_val.jsonl"))
       for r in map(json.loads, open(f, encoding="utf-8")) if CJK.search(r["prediction"])]
print("Câu trả lời còn chữ CJK:", len(bad), bad[:5])
assert not bad, "Xử lý chữ CJK không có tác dụng: dừng lại, báo Tuấn (kiểm tra bước sinh lại trong src/llm.py)"
""")
    nb.md("## 4. Test 400 (chỉ khi `RUN_TEST = True`)")
    nb.code(r"""
if RUN_TEST:
    get_ipython().system('python -m scripts.run_baseline --split test > outputs/run_test.log 2>&1; grep -v -E "it/s\\]|s/it\\]" outputs/run_test.log | tail -40; grep -q EngineDeadError outputs/run_test.log && (echo "=== LỖI GỐC ==="; grep -n -m1 -A60 -E "Traceback|ERROR" outputs/run_test.log)')
else:
    print("Bỏ qua test (RUN_TEST = False)")
""")
    nb.md("## 5. Đóng gói kết quả")
    nb.code(r"""
!cd outputs && rm -f ../b5_outputs.zip && zip -q ../b5_outputs.zip *.jsonl *.log llm_cache.sqlite
!ls -la b5_outputs.zip && unzip -l b5_outputs.zip
""")
    nb.save(OUT)


if __name__ == "__main__":
    main()
