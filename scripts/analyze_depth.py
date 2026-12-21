"""Bằng chứng mất ở đâu trong cơ chế CLAIMS (GĐ6, khám phá, không cần GPU): theo từng bước B2 -> A1 -> A2 -> Full, theo
vị trí claim chứa đáp án trong cây tóm tắt, và một cổng "đủ thì dùng tóm tắt" lý tưởng cứu được bao nhiêu.

    python -m scripts.analyze_depth

Bảng vị trí chỉ xét câu mà đoạn thô (B2, B2g) đã đủ, nên mọi trường hợp không đủ đều do bước tóm tắt.
Claim chứa đáp án = claim phủ nhiều âm tiết đáp án nhất. Đây là độ đo từ vựng gần đúng.
"""
from __future__ import annotations

import json
import random
from collections import defaultdict
from pathlib import Path

from scripts.analyze_loss import answer_tokens, coverage
from scripts.analyze_multihop import holm
from src.data import read_jsonl
from src.evaluate import mcnemar

PLACES = ("gốc", "tầng 1", "tầng 2+", "ngoài cây")


def locate(graph: dict, tokens: set[str], deepest: bool = False) -> tuple[str, str, int, float]:
    """(vị trí, claim_id, số claim cùng tầng, độ phủ). Hòa độ phủ: lấy claim gần gốc nhất, hoặc xa nhất nếu `deepest`."""
    depth: dict[str, int] = {}
    size: dict[str, int] = {}
    for layers in graph["layers"].values():
        for d, layer in enumerate(reversed(layers)):  # phần tử cuối là gốc
            for c in layer:
                if d < depth.get(c, 99):
                    depth[c], size[c] = d, len(layer)
    sign = 1 if deepest else -1
    cov = {c["claim_id"]: coverage(tokens, c["text"]) for c in graph["claims"]}
    best = max(cov, key=lambda c: (cov[c], sign * depth.get(c, 99)))
    d = depth.get(best)
    return PLACES[3 if d is None else min(d, 2)], best, size.get(best, 0), cov[best]


def ci(xs: list[bool], n: int = 2000) -> str:
    rng = random.Random(42)
    b = sorted(sum(rng.choices(xs, k=len(xs))) / len(xs) for _ in range(n))
    return f"[{b[int(n * .025)]:.2f}, {b[int(n * .975)]:.2f}]"


def rate(xs) -> float:
    xs = list(xs)
    return sum(xs) / len(xs)


def labels(folder: str, name: str, positive: str) -> dict[str, bool]:
    return {r["question_idx"]: r["label"] == positive for r in read_jsonl(f"outputs/{folder}/{name}.jsonl")}


def gate(suff: dict[str, bool], raw: dict[str, bool], summ: dict[str, bool]) -> float:
    """Tỉ lệ ĐÚNG nếu biết trước nhãn: tóm tắt đủ thì dùng tóm tắt, không thì dùng đoạn thô."""
    return rate(summ[k] if ok else raw[k] for k, ok in suff.items())


def steps(keep) -> None:
    """P(đủ) và tỉ lệ ĐÚNG theo từng bước biến đổi trên test; p McNemar, Holm trong nhóm ba bước."""
    chain = ("B2", "A1", "A2", "Full")
    if not all(Path(f"outputs/sufficiency/{c}_test.jsonl").exists() for c in chain):
        print("  thiếu nhãn A1/A2: chạy scripts.run_sufficiency --set steps")
        return
    for title, folder, pos in (("P(đủ)", "sufficiency", "DU"), ("ĐÚNG", "judge", "DUNG")):
        lab = {c: labels(folder, f"{c}_test", pos) for c in chain}
        ids = [k for k in lab["B2"] if keep(k)]
        pairs = [([lab[a][k] for k in ids], [lab[b][k] for k in ids]) for a, b in zip(chain, chain[1:])]
        for (a, b), (x, y), p in zip(zip(chain, chain[1:]), pairs, holm([mcnemar(x, y) for x, y in pairs])):
            print(f"  {title:6} {a:4} -> {b:4}  {rate(x):.3f} -> {rate(y):.3f}  Δ {rate(y) - rate(x):+.3f}"
                  f"  chỉ trước {sum(i and not j for i, j in zip(x, y))} / chỉ sau {sum(j and not i for i, j in zip(x, y))}"
                  f"  p Holm {p:.4f}")


def table(name: str, raw: str, summ: str, split: str, suff_split: str, keep, deepest=False, min_cov=0.0) -> None:
    by = lambda p: {r["question_idx"]: r for r in read_jsonl(p)}
    ctx, graphs = by(f"outputs/{raw}_{split}.jsonl"), by(f"outputs/graphs/{summ}_{split}.jsonl")
    s_raw, s_sum = (by(f"outputs/sufficiency/{c}_{suff_split}.jsonl") for c in (raw, summ))
    j_raw, j_sum = (labels("judge", f"{c}_{split}", "DUNG") for c in (raw, summ))
    rows, acc, near = defaultdict(list), defaultdict(list), []
    for k, r in ctx.items():
        tokens = answer_tokens(r["reference"], r["question"])
        if not keep(k) or not tokens or s_raw[k]["label"] != "DU":
            continue
        place, best, size, cov = locate(graphs[k], tokens, deepest)
        if cov < min_cov:
            continue
        ok = s_sum[k]["label"] == "DU"
        rows[place].append(ok)
        acc[place].append((j_raw[k], j_sum[k]))
        if place == "tầng 1":
            near.append((size, ok, best in graphs[k]["top_claims"]))
    print(f"\n{name}: {sum(map(len, rows.values()))} câu có đoạn thô đủ")
    for p in PLACES:
        if rows[p]:
            print(f"  {p:10} n {len(rows[p]):4}  P(đủ sau tóm tắt) {sum(rows[p]) / len(rows[p]):.3f} {ci(rows[p])}"
                  f"  ĐÚNG: đoạn thô {rate([a for a, _ in acc[p]]):.3f}, tóm tắt {rate([b for _, b in acc[p]]):.3f}")
    print(f"  tầng 1 mà claim nằm trong top-10 (bị loại khỏi gốc vì là láng giềng): {sum(t for *_, t in near)}")
    for lo, hi in ((1, 20), (21, 10**6)):
        xs = [ok for size, ok, _ in near if lo <= size <= hi]
        if xs:
            print(f"  tầng 1 có {'≤ 20' if lo == 1 else '> 20'} claim: n {len(xs):3}  P(đủ) {sum(xs) / len(xs):.3f} {ci(xs)}")


def main() -> None:
    bad = set(json.load(open("outputs/qa_errors_final.json", encoding="utf-8")))
    ev = set(json.load(open("docs/giai_doan_3/multihop_split.json", encoding="utf-8"))["eval"])
    test, multi = ("B2", "Full", "test", "test"), ("B2g", "Fullg", "multihop", "multihop_eval")
    for name, keep in (("Test 400", lambda k: True), ("Test sạch", lambda k: k not in bad)):
        print(f"\n{name}, từng bước")
        steps(keep)
    print("\nCổng lý tưởng theo nhãn đủ / không đủ (đoạn thô | tóm tắt | cổng)")
    for raw, summ, split, suff in (test, multi):
        r, s = (labels("judge", f"{c}_{split}", "DUNG") for c in (raw, summ))
        ok = labels("sufficiency", f"{summ}_{suff}", "DU")
        print(f"  {suff:14} {rate(r[k] for k in ok):.3f} | {rate(s[k] for k in ok):.3f} | {gate(ok, r, s):.3f}")
    table("Test 400", *test, lambda k: True)
    table("Test sạch", *test, lambda k: k not in bad)
    table("Multi-hop eval 120", *multi, ev.__contains__)
    print("\nKiểm độ bền: đổi cách phá hòa (claim xa gốc nhất), rồi chỉ giữ claim phủ ≥ 0,5 đáp án")
    for kw in ({"deepest": True}, {"min_cov": 0.5}):
        table(f"Test 400 {kw}", *test, lambda k: True, **kw)
        table(f"Multi-hop eval 120 {kw}", *multi, ev.__contains__, **kw)


if __name__ == "__main__":
    main()
