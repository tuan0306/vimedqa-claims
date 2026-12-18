"""Mẫu chấm tay mù để kiểm judge (docs/judge.md, mục "Chấm tay (P4/N2)").

    python -m scripts.make_human_check --n 120 --n-multihop 60

Lấy mẫu phân tầng theo (tập, cấu hình), seed 42, từ mọi câu trả lời đã có nhãn judge; bỏ trùng (câu hỏi, câu trả lời)
vì judge cache theo cặp này. Trộn thứ tự. Ghi:
- outputs/human_check/sheet_{don_buoc,multihop}.csv: id, câu hỏi, đáp án mẫu, (thực thể ẩn), câu trả lời, cột trống
  để chấm. Không có tên cấu hình, không có nhãn judge.
- outputs/human_check/key.json: id -> (tập, cấu hình, question_idx, nhãn judge; multi-hop thêm thuc_the, noi_dung của
  judge). Không đưa file này cho người chấm.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path

from scripts.run_metrics import answer_files
from src.data import load_multihop, read_jsonl

OUT = Path("outputs")
JUDGE_FIELDS = ("thuc_the", "noi_dung")  # hai trường judge của câu multi-hop, để tính đồng ý từng trường


def stratified(pool: dict[tuple[str, str], list[dict]], n: int, rng: random.Random) -> list[dict]:
    """Chia n đều cho các tầng (dư chia cho tầng đầu theo thứ tự đã trộn), mỗi tầng rút không hoàn lại."""
    keys = sorted(pool)
    rng.shuffle(keys)
    picked, seen = [], set()
    for i, k in enumerate(keys):
        want = n // len(keys) + (i < n % len(keys))
        cands = [r for r in pool[k] if (r["question_idx"], r["prediction"]) not in seen]
        for r in rng.sample(cands, min(want, len(cands))):
            seen.add((r["question_idx"], r["prediction"]))
            picked.append(r)
    rng.shuffle(picked)
    return picked


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--n", type=int, default=120, help="Số câu một bước (val + test)")
    p.add_argument("--n-multihop", type=int, default=60)
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()
    rng = random.Random(args.seed)
    hidden = {q["question_idx"]: q["hidden_entity"] for q in load_multihop("data")}
    pools: dict[str, dict] = {"don_buoc": {}, "multihop": {}}
    for split, config, path in answer_files():
        jpath = OUT / "judge" / path.name
        if not jpath.exists():
            continue
        lab = {r["question_idx"]: r for r in read_jsonl(jpath)}
        rows = [r | {"split": split, "config": config, "judge": lab[r["question_idx"]]["label"]}
                | {k: lab[r["question_idx"]][k] for k in JUDGE_FIELDS if k in lab[r["question_idx"]]}
                for r in read_jsonl(path) if r["question_idx"] in lab]
        pools["multihop" if split.startswith("multihop") else "don_buoc"][(split, config)] = rows
    (OUT / "human_check").mkdir(exist_ok=True)
    key = {}
    for kind, n in (("don_buoc", args.n), ("multihop", args.n_multihop)):
        sample = stratified(pools[kind], n, rng)
        cols = ["id", "cau_hoi", "dap_an_mau"] + (["thuc_the_an"] if kind == "multihop" else []) + ["cau_tra_loi"] \
            + (["thuc_the", "noi_dung"] if kind == "multihop" else ["nhan"]) + ["ly_do"]
        with open(OUT / "human_check" / f"sheet_{kind}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, cols)
            w.writeheader()
            for i, r in enumerate(sample, 1):
                hid = f"{kind[0]}{i:03d}"
                key[hid] = {k: r[k] for k in ("split", "config", "question_idx", "judge", *JUDGE_FIELDS) if k in r}
                w.writerow({"id": hid, "cau_hoi": r["question"], "dap_an_mau": r["reference"],
                            "cau_tra_loi": r["prediction"]}
                           | ({"thuc_the_an": hidden[r["question_idx"]]} if kind == "multihop" else {}))
        print(f"{kind}: {len(sample)} câu, {len(pools[kind])} tầng")
    (OUT / "human_check" / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
