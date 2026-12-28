"""GĐ5: chấm ngữ cảnh đưa vào LLM là đủ hay không đủ để trả lời (docs/giai_doan_5/README.md, 3.2).

Chạy (GEMINI_API_KEY trong biến môi trường, như scripts/run_judge.py):
    python -m scripts.run_sufficiency --model gemini-3.5-flash-lite --set dev       # val 100 + multi-hop dev 60
    python -m scripts.run_sufficiency --model gemini-3.5-flash-lite --set confirm   # test 400 + multi-hop eval 120, MỘT LẦN
    python -m scripts.run_sufficiency --model gemini-3.5-flash-lite --set steps     # A1, A2 test 400 (GĐ6, khám phá)

Dùng lại bộ chạy của judge (lô, gọi lại, cache); trường `prediction` của mỗi mục là văn bản ngữ cảnh, không phải câu trả
lời. Ghi outputs/sufficiency/<cấu hình>_<tập>.jsonl khi mọi câu của file đã có nhãn; chạy lại lệnh để chấm tiếp.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from scripts.run_judge import Task, cache_key, gemini_call, judge_items, log, parse_rows
from src.data import load_multihop, read_jsonl, write_jsonl
from src.prompts import SUFF_VERSION, sufficiency_prompt

OUT = Path("outputs")
SPLIT = Path("docs/giai_doan_3/multihop_split.json")
# tập -> (file cấu hình_split trong outputs/, tập con multi-hop hoặc None, tên file ra)
SETS = {
    "dev": [("B2_val", None, "B2_val"), ("Full_val", None, "Full_val"),
            ("B2g_multihop", "dev", "B2g_multihop_dev"), ("Fullg_multihop", "dev", "Fullg_multihop_dev")],
    "confirm": [("B2_test", None, "B2_test"), ("Full_test", None, "Full_test"),
                ("B2g_multihop", "eval", "B2g_multihop_eval"), ("Fullg_multihop", "eval", "Fullg_multihop_eval")],
    "steps": [("A1_test", None, "A1_test"), ("A2_test", None, "A2_test")],  # GĐ6, khám phá: mất ở bước nào
    # Thực nghiệm bổ sung GĐ6 (docs/giai_doan_6/README.md): K, F, G (120 câu eval), V, M
    "gd6-k": [(f"{c}_test", None, f"{c}_test") for c in ("A1cut", "TreeCut", "LayerCut", "B2cut")],
    "gd6-f": [(f"{c}_fresh", None, f"{c}_fresh") for c in ("B2", "B2cut", "A1", "A1cut", "TreeCut", "LayerCut", "A2", "Full")],
    "gd6-g": [(f"{c}_multihop_eval", "eval", f"{c}_multihop_eval")
              for c in ("A1g", "A1cutg", "TreeCutg", "LayerCutg", "A2g", "B2gcut")],
    "gd6-v": [(f"{c}_vihermes", None, f"{c}_vihermes") for c in ("B2", "B2cut", "TreeCut", "Full")],
    # GĐ6(2) khối C: model viết 14B, model trả lời 7B; ngữ cảnh của B2 trùng khối F nên không chấm lại
    "gd6-c": [(f"{c}-w14_fresh", None, f"{c}-w14_fresh") for c in ("B2cut", "A1", "Full")],
    # GĐ6(3): khối Q (prompt tóm tắt có câu hỏi, 600 câu), khối R (đoạn đúng ở hạng 2–5)
    "gd6-q": [(f"{c}_{s}", None, f"{c}_{s}") for s in ("test", "fresh") for c in ("Full-cq", "B2cut-cq", "A2-cq")],
    "gd6-r": [(f"{c}_hard", None, f"{c}_hard") for c in ("B2cut", "Full")],
    "rerun": [("Full-rerun_test", None, "Full-rerun_test")],  # GĐ6(3) mục 12
    "gd6-m": [(f"{c}-llama_fresh", None, f"{c}-llama_fresh") for c in ("B2", "B2cut", "TreeCut", "Full")],
}


def parse_sufficiency(raw: str | None, n: int, multihop: bool) -> list[dict] | None:
    """Bằng chứng từng mục: dang, y_chinh [{y, trich, gan}], mau_thuan, (multi-hop) noi. Sai định dạng thì None."""

    def read(d: dict) -> dict | None:
        ideas = d.get("y_chinh")
        ok = (d.get("dang") in ("THUONG", "DANH_SACH") and isinstance(ideas, list) and ideas
              and all(isinstance(i, dict) and isinstance(i.get("y"), str) and isinstance(i.get("trich"), str)
                      and i.get("gan") in ("CO", "KHONG") and (i["trich"].strip() or i["gan"] == "KHONG") for i in ideas)
              and all(isinstance(d.get(f), str) for f in (("mau_thuan", "noi") if multihop else ("mau_thuan",))))
        return {k: d[k] for k in ("dang", "y_chinh", "mau_thuan", *(["noi"] if multihop else []))} if ok else None

    return parse_rows(raw, n, read)


def verdict(r: dict, multihop: bool) -> dict:
    """Nhãn tính bằng luật cố định từ bằng chứng (README 3.2): mâu thuẫn -> SAI_LECH; đủ ý gắn đúng đối tượng (và có câu nối
    nếu multi-hop) -> DU; đủ ý nhưng không gắn hoặc thiếu câu nối -> ROI_RAC; còn lại THIEU. Đủ ý: mọi ý chính, riêng câu
    danh sách là ít nhất một nửa."""
    ideas = r["y_chinh"]
    need = len(ideas) / 2 if r["dang"] == "DANH_SACH" else len(ideas)
    found = sum(bool(i["trich"].strip()) for i in ideas)
    linked = sum(bool(i["trich"].strip()) and i["gan"] == "CO" for i in ideas)
    if r["mau_thuan"].strip():
        loai = "SAI_LECH"
    elif linked >= need and (not multihop or r["noi"].strip()):
        loai = "KHONG"
    else:
        loai = "ROI_RAC" if found >= need else "THIEU"
    return {"label": "DU" if loai == "KHONG" else "KHONG_DU", "loai": loai, "k": linked, "n": len(ideas), **r}


SUFFICIENCY = Task(
    SUFF_VERSION, sufficiency_prompt, parse_sufficiency,
    verdict, {"dang": "THUONG", "y_chinh": [{"y": "ngữ cảnh rỗng", "trich": "", "gan": "KHONG"}], "mau_thuan": "", "noi": ""},
)


def select(rows: list[dict], ids: set[str]) -> list[dict]:
    out = [r for r in rows if r["question_idx"] in ids]
    assert {r["question_idx"] for r in out} == ids, "thiếu câu của tập con"
    return out


def load_items(path: Path, ids: set[str] | None, hidden: dict[str, str] | None) -> list[dict]:
    """Các mục cần chấm của một file câu trả lời; không mang theo câu trả lời của model. Câu không có ngữ cảnh (không tách
    được claim nào) là văn bản rỗng: judge_items gán KHONG_DU, không gọi API."""
    rows = read_jsonl(path)
    return [{k: r[k] for k in ("question_idx", "question", "reference", "config")} | {"prediction": r["context"] or ""}
            | ({"hidden_entity": hidden[r["question_idx"]]} if hidden else {})
            for r in (select(rows, ids) if ids else rows)]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", required=True)
    p.add_argument("--set", choices=SETS, required=True)
    p.add_argument("--batch-size", type=int, default=3)
    p.add_argument("--max-calls", type=int, default=450)
    args = p.parse_args()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        p.error("chưa đặt biến môi trường GEMINI_API_KEY")

    split = json.loads(SPLIT.read_text(encoding="utf-8"))
    hidden = {q["question_idx"]: q["hidden_entity"] for q in load_multihop("data")}
    files = [(out, load_items(OUT / f"{src}.jsonl", set(split[sub]) if sub else None, hidden if sub else None))
             for src, sub, out in SETS[args.set]]
    results = judge_items([it for _, items in files for it in items], gemini_call(args.model, api_key), args.batch_size,
                          args.max_calls, OUT / "sufficiency_cache.sqlite", model=args.model, task=SUFFICIENCY)
    for name, items in files:
        rows = [results.get(cache_key(it["question_idx"], it["prediction"], SUFF_VERSION)) for it in items]
        if None in rows:
            log.warning("%s: còn %d/%d câu chưa chấm, chưa ghi file (chạy lại lệnh)", name, rows.count(None), len(rows))
            continue
        n = write_jsonl([{"question_idx": it["question_idx"], "config": it["config"], **r, "suff_version": SUFF_VERSION}
                         for it, r in zip(items, rows)], OUT / "sufficiency" / f"{name}.jsonl")
        log.info("Ghi %s (%d dòng)", name, n)


if __name__ == "__main__":
    main()
