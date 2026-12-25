"""Bảng độ đo đầy đủ cho mọi file câu trả lời (outputs/<cấu hình>_<tập>[_dev].jsonl, bỏ lượt thử _n20).

    python -m scripts.run_metrics                 # ROUGE-L, BLEU-4, judge; BERTScore nếu đã có cache
    python -m scripts.run_metrics --bertscore     # tính thêm BERTScore (cần torch, chạy trên Kaggle/Colab)

Mỗi dòng: số câu, tỉ lệ ĐÚNG judge (strict) + CI bootstrap 95%, tỉ lệ ĐÚNG + MỘT PHẦN, ROUGE-L + CI, BLEU-4,
BERTScore F1, độ dài câu trả lời (ký tự), số câu judge còn thiếu. Ghi outputs/metrics/metrics.csv.
Judge là độ đo chính; độ đo chồng lấp chữ là độ đo phụ để đối chiếu với bài ViMedAQA (experiment_plan.md).
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
from pathlib import Path

from src.data import read_jsonl
from src.evaluate import bertscore_f1, bleu, bootstrap_ci, rouge_l

OUT = Path("outputs")
NAME = re.compile(r"^(?P<config>.+)_(?P<split>val|test|multihop|fresh|vihermes)(?P<subset>_dev|_eval)?\.jsonl$")
COLUMNS = ["split", "config", "n", "judge_dung", "judge_lo", "judge_hi", "judge_dung_motphan", "judge_missing",
           "rouge_l", "rouge_lo", "rouge_hi", "bleu4", "bertscore_f1", "pred_chars"]


def answer_files(out: Path = OUT) -> list[tuple[str, str, Path]]:
    """(tập, cấu hình, đường dẫn) cho mọi file câu trả lời đủ câu, xếp theo tập rồi cấu hình."""
    found = []
    for p in out.glob("*.jsonl"):
        m = NAME.match(p.name)
        if m:
            found.append((m["split"] + (m["subset"] or ""), m["config"], p))
    return sorted(found)


def row_metrics(rows: list[dict], labels: dict[str, str], bert: list[float] | None) -> dict:
    preds, refs = [r["prediction"] for r in rows], [r["reference"] for r in rows]
    rl = bootstrap_ci(rouge_l(preds, refs))
    out = {"n": len(rows), "rouge_l": rl[0], "rouge_lo": rl[1], "rouge_hi": rl[2], "bleu4": bleu(preds, refs),
           "bertscore_f1": statistics.mean(bert) if bert else None,
           "pred_chars": statistics.mean(len(p) for p in preds)}
    lab = [labels.get(r["question_idx"]) for r in rows]
    out["judge_missing"] = sum(x is None for x in lab)
    if out["judge_missing"] == 0:  # chỉ báo tỉ lệ khi chấm đủ, tránh lệch do thiếu câu
        j = bootstrap_ci([float(x == "DUNG") for x in lab])
        out |= {"judge_dung": j[0], "judge_lo": j[1], "judge_hi": j[2],
                "judge_dung_motphan": statistics.mean(x in ("DUNG", "MOT_PHAN") for x in lab)}
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--bertscore", action="store_true", help="Tính BERTScore còn thiếu (cần torch + GPU)")
    p.add_argument("--shard", default="0/1", help="i/n: chỉ xử lý file thứ i, i+n, ... (mỗi GPU một phần)")
    args = p.parse_args()
    (OUT / "metrics").mkdir(exist_ok=True)
    table = []
    shard, n_shards = map(int, args.shard.split("/"))
    for split, config, path in answer_files()[shard::n_shards]:
        rows = read_jsonl(path)
        jpath = OUT / "judge" / path.name
        labels = {r["question_idx"]: r["label"] for r in read_jsonl(jpath)} if jpath.exists() else {}
        bpath = OUT / "metrics" / f"bertscore_{path.stem}.json"
        if args.bertscore and not bpath.exists():
            bpath.write_text(json.dumps(bertscore_f1([r["prediction"] for r in rows], [r["reference"] for r in rows])))
        bert = json.loads(bpath.read_text()) if bpath.exists() else None
        table.append({"split": split, "config": config} | row_metrics(rows, labels, bert))
    if n_shards > 1:  # một phần các file: chỉ để tính BERTScore, không ghi đè bảng đầy đủ
        return
    with open(OUT / "metrics" / "metrics.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLUMNS)
        w.writeheader()
        w.writerows({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()} for r in table)
    fmt = lambda v, d=3: "-" if v is None else f"{v:.{d}f}"
    print(f"{'tập':13}{'cấu hình':12}{'n':>4}{'ĐÚNG [CI95]':>20}{'Đ+MP':>7}{'thiếu':>6}{'ROUGE-L':>8}{'BLEU4':>7}"
          f"{'BERTS':>7}{'ký tự':>7}")
    for r in table:
        ci = f"{fmt(r.get('judge_dung'))} [{fmt(r.get('judge_lo'), 2)},{fmt(r.get('judge_hi'), 2)}]" \
            if r.get("judge_dung") is not None else "-"
        print(f"{r['split']:13}{r['config']:12}{r['n']:>4}{ci:>20}{fmt(r.get('judge_dung_motphan')):>7}"
              f"{r['judge_missing']:>6}{fmt(r['rouge_l']):>8}{fmt(r['bleu4']):>7}{fmt(r['bertscore_f1']):>7}"
              f"{r['pred_chars']:>7.0f}")
    print(f"\nGhi {OUT / 'metrics' / 'metrics.csv'} ({len(table)} dòng)")


if __name__ == "__main__":
    main()
