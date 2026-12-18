"""GĐ3 T1 (RQ3): thông tin của đáp án mất ở đâu dọc pipeline CLAIMS (docs/giai_doan_3/README.md, mục 1.2–1.5).

    python -m scripts.analyze_loss                       # val (Full), multi-hop (Full, Fullg); test nếu đã có file

Độ phủ đáp án của một văn bản = tỉ lệ âm tiết của đáp án mẫu (bỏ âm tiết đã có trong câu hỏi; tách bằng
src.retrieval.tokenize) có trong văn bản. Độ đo gần đúng, có sàn nhiễu: chỉ so tương đối giữa các bước trên cùng tập đoạn.
Ba bảng:
1. Độ phủ theo bước: đoạn văn → mọi claim (S1) → top-10 claim → cây quanh claim of interest (S7) → claim gốc → tóm tắt (S8).
2. Âm tiết đáp án xuất hiện lần đầu ở tầng d của cây (0 = claim of interest): tỉ lệ còn trong bản tóm tắt của cây đó.
3. Tỉ lệ ĐÚNG (judge) theo độ phủ của ngữ cảnh đưa vào LLM, cho từng cấu hình.
"""

from __future__ import annotations

import statistics
from collections import defaultdict
from pathlib import Path

from src.data import read_jsonl
from src.retrieval import tokenize

OUT = Path("outputs")
STAGES = ("đoạn văn", "mọi claim (S1)", "top-10 claim", "cây quanh CoI (S7)", "claim gốc CoI", "tóm tắt (S8)")
BINS = ((0.0, 0.5), (0.5, 0.8), (0.8, 1.01))
MAX_DEPTH = 4  # gộp tầng >= 4


def answer_tokens(reference: str, question: str) -> set[str]:
    return set(tokenize(reference)) - set(tokenize(question))


def coverage(tokens: set[str], text: str | None) -> float:
    """Tỉ lệ âm tiết đáp án có trong văn bản; đáp án không còn âm tiết nào ngoài câu hỏi thì coi là phủ đủ."""
    if not tokens:
        return 1.0
    return len(tokens & set(tokenize(text or ""))) / len(tokens)


def stage_texts(graph: dict, chunk_text: dict[str, str]) -> dict[str, str]:
    """Văn bản còn giữ ở mỗi bước, từ một dòng file đồ thị (P10_graph.md)."""
    by = {c["claim_id"]: c["text"] for c in graph["claims"]}
    coi = graph["claims_of_interest"]
    tree = {x for k in coi for layer in graph["layers"][k] for x in layer}
    return dict(zip(STAGES, (
        " ".join(chunk_text[c] for c in graph["chunk_ids"]),
        " ".join(by.values()),
        " ".join(by[c] for c in graph["top_claims"]),
        " ".join(by[c] for c in tree),
        " ".join(by[c] for c in coi),
        " ".join(graph["summaries"][k] for k in coi),
    )))


def depth_retention(graph: dict, tokens: set[str]) -> dict[int, list[int]]:
    """{tầng: [số âm tiết đáp án còn trong tóm tắt, tổng số]}; tầng = lần đầu âm tiết xuất hiện, tính từ gốc cây."""
    by = {c["claim_id"]: c["text"] for c in graph["claims"]}
    out: dict[int, list[int]] = defaultdict(lambda: [0, 0])
    for k in graph["claims_of_interest"]:
        kept, seen = set(tokenize(graph["summaries"][k])), set()
        for d, layer in enumerate(reversed(graph["layers"][k])):  # layers xếp từ ngoài vào, phần tử cuối là gốc
            new = (set(tokenize(" ".join(by[c] for c in layer))) & tokens) - seen
            seen |= new
            out[min(d, MAX_DEPTH)][0] += len(new & kept)
            out[min(d, MAX_DEPTH)][1] += len(new)
    return out


def main() -> None:
    runs = [(s, c) for s, c in (("val", "Full"), ("test", "Full"), ("multihop", "Full"), ("multihop", "Fullg"))
            if (OUT / "graphs" / f"{c}_{s}.jsonl").exists()]
    need = {cid for s, c in runs for g in read_jsonl(OUT / "graphs" / f"{c}_{s}.jsonl") for cid in g["chunk_ids"]}
    chunk_text = {c["chunk_id"]: c["text"] for c in read_jsonl(Path("data") / "chunks.jsonl") if c["chunk_id"] in need}

    print("1. Độ phủ đáp án theo bước (trung bình)")
    print(f"{'':22}" + "".join(f"{f'{c} ({s})':>18}" for s, c in runs))
    table, depth = {}, {}
    for s, c in runs:
        ans = {r["question_idx"]: r for r in read_jsonl(OUT / f"{c}_{s}.jsonl")}
        cov, dep = defaultdict(list), defaultdict(lambda: [0, 0])
        for g in read_jsonl(OUT / "graphs" / f"{c}_{s}.jsonl"):
            a = ans[g["question_idx"]]
            t = answer_tokens(a["reference"], a["question"])
            for stage, text in stage_texts(g, chunk_text).items():
                cov[stage].append(coverage(t, text))
            for d, (k, n) in depth_retention(g, t).items():
                dep[d][0] += k
                dep[d][1] += n
        table[(s, c)], depth[(s, c)] = cov, dep
    for stage in STAGES:
        print(f"{stage:22}" + "".join(f"{statistics.mean(table[r][stage]):>18.2f}" for r in runs))

    print("\n2. Âm tiết đáp án xuất hiện lần đầu ở tầng d: tỉ lệ còn trong bản tóm tắt (số âm tiết)")
    for d in range(MAX_DEPTH + 1):
        label = f"tầng {d}{'+' if d == MAX_DEPTH else ''}"
        print(f"{label:22}" + "".join(
            f"{f'{depth[r][d][0] / depth[r][d][1]:.0%} ({depth[r][d][1]})' if depth[r][d][1] else '-':>18}"
            for r in runs))

    print("\n3. Tỉ lệ ĐÚNG theo độ phủ của ngữ cảnh (số câu)")
    print(f"{'':16}{'độ phủ TB':>10}" + "".join(f"{f'[{lo:.1f}, {min(hi, 1):.1f})':>16}" for lo, hi in BINS))
    for s in ("val", "test", "multihop"):
        for c in ("B2", "A1", "A2", "Full", "H", "B2g", "Fullg", "B2+hop", "B2+S", "B2+hop+S"):
            ans_path, lab_path = OUT / f"{c}_{s}.jsonl", OUT / "judge" / f"{c}_{s}.jsonl"
            if not (ans_path.exists() and lab_path.exists()):
                continue
            lab = {r["question_idx"]: r["label"] for r in read_jsonl(lab_path)}
            pts = [(coverage(answer_tokens(r["reference"], r["question"]), r["context"]),
                    lab[r["question_idx"]] == "DUNG") for r in read_jsonl(ans_path)]
            cells = []
            for lo, hi in BINS:
                g = [ok for x, ok in pts if lo <= x < hi]
                cells.append(f"{sum(g) / len(g):.2f} ({len(g)})" if g else "-")
            print(f"{f'{c} ({s})':16}{statistics.mean(x for x, _ in pts):>10.2f}" + "".join(f"{x:>16}" for x in cells))


if __name__ == "__main__":
    main()
