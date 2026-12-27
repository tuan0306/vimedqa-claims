"""GĐ6: các phép so đặt trước và bảng từng bước (docs/giai_doan_6/README.md, mục 5).

    python -m scripts.analyze_gd6          # khối nào chưa đủ nhãn thì bỏ qua và nói rõ

K (4 phép, 600 câu = test 400 + 200 mới), F, V, M (2 phép mỗi nhóm). McNemar chính xác hai phía, CI bootstrap ghép cặp
95%, Holm trong từng nhóm. Nhóm K luôn báo riêng test 400, 200 câu mới và gộp; p Holm chỉ tính trên tập gộp.
P(đủ) lấy từ outputs/sufficiency, ĐÚNG từ outputs/judge. Trên test, B2 và Full trong phép so với cấu hình mới là bản sinh
lại cùng lượt (-gd6); A1, A2 là số chính thức. Bảng từng bước, khối G và phân theo loại câu chỉ là mô tả.
Khối X (thêm 26/12, khám phá): phép so ĐÚNG chia theo vị trí bằng chứng trong 5 đoạn, theo câu B0 đã trả lời đúng hay chưa,
và theo việc hai ngữ cảnh cùng đủ hay không. Không chọn hay sửa cấu hình nào.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from scripts.analyze_gold_rank import GROUPS, rank_group
from scripts.analyze_human_check import HC, read_xlsx
from scripts.analyze_loss import gold_rank
from scripts.analyze_multihop import compare, holm
from scripts.analyze_robustness import H1, KINDS, cue
from src.data import load_multihop, read_jsonl
from src.retrieval import gold_chunk_ids

OUT = Path("outputs")
CHAIN = ("B2", "A1", "A1cut", "TreeCut", "LayerCut", "A2", "Full", "B2cut")
CHAIN_G = {"B2": "B2g", "B2cut": "B2gcut"} | {c: c + "g" for c in CHAIN if not c.startswith("B2")}
SHORT = ("B2", "B2cut", "TreeCut", "Full")
Pair = tuple[str, str, str, str]  # (tên phép so, độ đo, cấu hình trước, cấu hình sau)
K: list[Pair] = [("K1 rút ngắn", "P(đủ)", "A1", "A1cut"), ("K2 đồ thị chọn", "P(đủ)", "A1cut", "TreeCut"),
                 ("K3 viết lại", "P(đủ)", "LayerCut", "A2"), ("K4 pipeline / cắt ngắn", "ĐÚNG", "Full", "B2cut")]
B2_FULL: list[Pair] = [("1", "ĐÚNG", "B2", "Full"), ("2", "P(đủ)", "B2", "Full")]
DESCRIBE: list[Pair] = [("cắt đoạn thô", "P(đủ)", "B2", "B2cut"), ("bỏ câu hỏi khi xếp", "P(đủ)", "TreeCut", "LayerCut"),
                        ("đoạn / claim cùng độ dài", "P(đủ)", "A1cut", "B2cut"), ("chia tầng", "P(đủ)", "A2", "Full"),
                        ("cắt đoạn thô", "ĐÚNG", "B2", "B2cut"), ("đoạn / claim cùng độ dài", "ĐÚNG", "A1cut", "B2cut"),
                        ("viết lại", "ĐÚNG", "LayerCut", "A2")]


def file_name(measure: str, config: str, split: str) -> str:
    if split == "multihop_eval":
        config = CHAIN_G[config]
        if measure == "ĐÚNG" and config in ("B2g", "Fullg"):
            split = "multihop"  # số chính thức của cả 180 câu; lọc 120 câu eval khi đọc
    elif split == "test" and measure == "ĐÚNG" and config in ("B2", "Full"):
        config += "-gd6"
    return f"{config}_{split}"


def load(measure: str, config: str, split: str, tag: str = "") -> dict[str, str] | None:
    """question_idx -> DUNG nếu đạt (đủ, hoặc trả lời ĐÚNG), như analyze_multihop.compare đọc; None nếu chưa có file."""
    folder, good = ("sufficiency", "DU") if measure == "P(đủ)" else ("judge", "DUNG")
    path = OUT / folder / f"{file_name(measure, config + tag, split)}.jsonl"
    if not path.exists():
        return None
    return {r["question_idx"]: "DUNG" if r["label"] == good else "SAI" for r in read_jsonl(path)}


def table(splits: tuple[str, ...], configs, tag: str = "") -> dict[tuple[str, str], dict[str, str]] | None:
    """(độ đo, cấu hình) -> nhãn, gộp các tập; None (và in tên) nếu thiếu file."""
    out = {}
    for m in ("P(đủ)", "ĐÚNG"):
        for c in configs:
            parts = [load(m, c, s, tag) for s in splits]
            if None in parts:
                print(f"  chưa đủ nhãn: {m} {c}{tag} {splits}")
                return None
            out[m, c] = {q: v for p in parts for q, v in p.items()}
            assert len(out[m, c]) == sum(map(len, parts)), "trùng question_idx giữa hai tập"
    return out


def share(lab: dict[str, str], ids: list[str]) -> float:
    return sum(lab[q] == "DUNG" for q in ids) / len(ids)


def rows(t: dict, pairs: list[Pair], ids: list[str], corrected: bool = False) -> list[dict]:
    res = [compare(t[m, a], t[m, b], ids) | {"name": n, "m": m, "a": a, "b": b, "n": len(ids),
                                          "pa": share(t[m, a], ids), "pb": share(t[m, b], ids)} for n, m, a, b in pairs]
    if corrected:
        for r, h in zip(res, holm([r["p"] for r in res])):
            r["holm"] = h
    return res


def show(res: list[dict]) -> None:
    for r in res:
        end = f"  Holm {r['holm']:.4f}" if "holm" in r else ""
        print(f"  {r['name']:25} {r['m']:5} {r['a']:>8} -> {r['b']:8} n {r['n']:>3}  {r['pa']:.3f} -> {r['pb']:.3f}  "
              f"Δ {r['diff']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}]  {r['only_a']:>3}/{r['only_b']:<3} p {r['p']:.4f}{end}")


def steps(t: dict, ids: list[str], configs) -> None:
    for m in ("P(đủ)", "ĐÚNG"):
        print(f"  {m:6}" + "".join(f"{c} {share(t[m, c], ids):.3f}   " for c in configs))


def block_k(bad: set[str]) -> None:
    print("\nNhóm K. Phép so đặt trước; p Holm chỉ trên tập gộp 600 câu")
    parts = {s: table((s,), CHAIN) for s in ("test", "fresh")}
    for name, splits in (("test 400", ("test",)), ("200 câu mới", ("fresh",)), ("gộp 600", ("test", "fresh"))):
        if any(parts[s] is None for s in splits):
            continue
        t = {k: {q: v for s in splits for q, v in parts[s][k].items()} for k in parts[splits[0]]}
        ids = list(t["P(đủ)", "B2"])
        print(f" {name}:")
        show(rows(t, K, ids, corrected=len(splits) == 2))
        steps(t, ids, CHAIN)
        print("  mô tả, p chưa hiệu chỉnh:")
        show(rows(t, DESCRIBE, ids))
        if splits == ("test",):
            print(" test sạch (bỏ câu lỗi dữ liệu), mô tả:")
            show(rows(t, K, [q for q in ids if q not in bad]))


def block_two(title: str, prefix: str, split: str, tag: str = "", by_topic: bool = False) -> None:
    print(f"\nNhóm {prefix}. {title}")
    t = table((split,), SHORT, tag)
    if t is None:
        return
    ids = list(t["P(đủ)", "B2"])
    show([r | {"name": prefix + r["name"]} for r in rows(t, B2_FULL, ids, corrected=True)])
    steps(t, ids, SHORT)
    print("  mô tả, p chưa hiệu chỉnh:")
    show(rows(t, [("cắt đoạn thô", "ĐÚNG", "B2", "B2cut"), ("pipeline / cắt ngắn", "ĐÚNG", "Full", "B2cut"),
                  ("pipeline / cắt ngắn", "P(đủ)", "Full", "B2cut"), ("cắt claim trong cây / tóm tắt", "P(đủ)", "TreeCut", "Full")], ids))
    if by_topic:
        topic = {r["question_idx"]: r["topic"] for r in read_jsonl(OUT / f"Full_{split}.jsonl")}
        for k in sorted(set(topic.values())):
            show([r | {"name": f"{k} {r['name']}"} for r in rows(t, B2_FULL, [q for q in ids if topic[q] == k])])


def block_g() -> None:
    print("\nKhối G. Multi-hop eval 120, đủ đoạn hai bài: chỉ mô tả")
    t = table(("multihop_eval",), CHAIN)
    if t is None:
        return
    ids = list(t["P(đủ)", "B2"])
    kind, source = {q["question_idx"]: cue(q["question"]) for q in load_multihop("data") if q["question_idx"] in set(ids)}, "regex"
    groups = {"tất cả": ids}
    if H1.exists():
        key = json.loads((HC / "h1_key.json").read_text(encoding="utf-8"))
        kind, source = {key[r["id"]]: r["loai_chi_dan"] for r in read_xlsx(H1)}, "người chấm H1"
        clean = set(json.loads((HC / "multihop_sach.json").read_text(encoding="utf-8")))
        groups["tập sạch (H1)"] = [q for q in ids if q in clean]
    groups |= {f"{name} ({source})": [q for q in ids if kind[q] == k] for k, name in KINDS.items()}
    for name, sub in groups.items():
        print(f" {name}, {len(sub)} câu")
        steps(t, sub, CHAIN)
    chain = [("", "P(đủ)", a, b) for a, b in zip(CHAIN[:6], CHAIN[1:7])] + [("", "ĐÚNG", "Full", "B2cut")]
    show(rows(t, chain, ids))


def evidence_first(chunk_ids: list[str], evidence: list[str]) -> bool:
    """Mọi đoạn bằng chứng đứng liền ở đầu danh sách, không có đoạn nhiễu xen trước đoạn nào."""
    return set(chunk_ids[:len(set(evidence))]) == set(evidence)


def show_groups(t: dict, pairs: list[Pair], groups: dict[str, list[str]]) -> None:
    for name, ids in groups.items():
        print(f" {name}, {len(ids)} câu")
        if ids:
            show(rows(t, pairs, ids))


def block_x() -> None:
    print("\nKhối X. Khám phá, p chưa hiệu chỉnh")
    pairs = [("cắt đoạn thô", "ĐÚNG", "B2", "B2cut"), ("pipeline / cắt ngắn", "ĐÚNG", "Full", "B2cut")]
    t, v = table(("test", "fresh"), SHORT), table(("vihermes",), SHORT)
    b0 = load("ĐÚNG", "B0", "test")
    if t is None or v is None or b0 is None:
        return
    chunks = defaultdict(list)
    for c in read_jsonl(Path("data/chunks.jsonl")):
        chunks[c["url"]].append(c)
    print("Hạng của đoạn đúng trong 5 đoạn B2, 600 câu:")
    ctx = {r["question_idx"]: r["chunk_ids"] for s in ("test", "fresh") for r in read_jsonl(OUT / f"B2_{s}.jsonl")}
    by_rank = {g: [] for g in GROUPS}
    for f in ("test_400", "fresh_200"):
        for q in read_jsonl(Path("data") / f"{f}.jsonl"):
            i = q["question_idx"]
            by_rank[rank_group(gold_rank(ctx[i], gold_chunk_ids(q, chunks[q["article_url"]])))].append(i)
    show_groups(t, pairs, by_rank)
    print("ViHERMES, vị trí các đoạn bằng chứng:")
    order = {r["question_idx"]: r["chunk_ids"] for r in read_jsonl(Path("data/vihermes/runs/rerank_vihermes.jsonl"))}
    first = {q["question_idx"]: evidence_first(order[q["question_idx"]], q["evidence_chunk_ids"])
             for q in read_jsonl(Path("data/vihermes/vihermes_160.jsonl"))}
    show_groups(v, pairs, {"bằng chứng đứng đầu": [q for q in first if first[q]],
                           "có đoạn nhiễu xen trước": [q for q in first if not first[q]]})
    print("Câu model tự trả lời được khi không có ngữ cảnh (B0), test 400:")
    show_groups(t, pairs, {"B0 đúng": [q for q in b0 if b0[q] == "DUNG"], "B0 không đúng": [q for q in b0 if b0[q] != "DUNG"]})
    print("Hai ngữ cảnh cùng đủ, 600 câu:")
    for a, b in (("B2", "Full"), ("B2cut", "Full")):
        both = [q for q in t["P(đủ)", a] if t["P(đủ)", a][q] == t["P(đủ)", b][q] == "DUNG"]
        show_groups(t, [("cùng đủ", "ĐÚNG", a, b)], {f"{a} và {b}": both})


def block_c() -> None:
    """GĐ6(2) khối C (docs/giai_doan_6(2)/README.md, mục 3): model viết 14B, model trả lời 7B, 200 câu mới."""
    print("\nNhóm C. Model viết 14B trên 200 câu mới; C1, C2 đặt trước")
    writers = {"7B": "", "14B": "-w14"}
    t = {(m, f"{c}/{w}"): load(m, c, "fresh", "" if (m, c) == ("P(đủ)", "B2") else tag)  # B2: cùng ngữ cảnh ở hai lượt
         for m in ("P(đủ)", "ĐÚNG") for c in ("B2", "B2cut", "A1", "Full") for w, tag in writers.items()}
    if None in t.values():
        print("  chưa đủ nhãn:", [k for k, v in t.items() if v is None])
        return
    ids = list(t["ĐÚNG", "Full/7B"])
    show(rows(t, [("C1 cỡ model viết", "ĐÚNG", "Full/7B", "Full/14B"),
                  ("C2 pipeline / cắt ngắn", "ĐÚNG", "Full/14B", "B2cut/14B")], ids, corrected=True))
    print("  mô tả, p chưa hiệu chỉnh:")
    show(rows(t, [("sinh lại, cùng ngữ cảnh", "ĐÚNG", "B2/7B", "B2/14B"), ("cỡ model viết", "ĐÚNG", "A1/7B", "A1/14B"),
                  ("cỡ model viết", "P(đủ)", "A1/7B", "A1/14B"), ("cỡ model viết", "P(đủ)", "Full/7B", "Full/14B"),
                  ("đoạn thô / pipeline", "ĐÚNG", "B2/14B", "Full/14B"), ("đoạn thô / pipeline", "P(đủ)", "B2/14B", "Full/14B")], ids))
    r14 = {("ĐÚNG", c): load("ĐÚNG", c, "fresh", "-w14r14") for c in ("B2", "B2cut", "Full")}
    if None not in r14.values():
        print("  model trả lời cũng là 14B:")
        show(rows(r14, [("đoạn thô / pipeline", "ĐÚNG", "B2", "Full"), ("pipeline / cắt ngắn", "ĐÚNG", "Full", "B2cut")], ids))


def block_q() -> None:
    """GĐ6(3) khối Q (docs/giai_doan_6(3)/README.md, mục 2): prompt tóm tắt có câu hỏi, 600 câu."""
    print("\nNhóm Q. Prompt tóm tắt có câu hỏi; Q1, Q2 đặt trước, p Holm chỉ trên tập gộp 600 câu")
    configs = ("B2", "B2cut", "A2", "Full", "Full-cq", "B2cut-cq", "A2-cq")
    parts = {s: table((s,), configs) for s in ("test", "fresh")}
    for name, splits in (("gộp 600", ("test", "fresh")), ("test 400", ("test",)), ("200 câu mới", ("fresh",))):
        if any(parts[s] is None for s in splits):
            continue
        t = {k: {q: v for s in splits for q, v in parts[s][k].items()} for k in parts[splits[0]]}
        ids = list(t["ĐÚNG", "Full"])
        print(f" {name}:")
        show(rows(t, [("Q1 thêm câu hỏi", "ĐÚNG", "Full", "Full-cq"),
                      ("Q2 pipeline / cắt ngắn", "ĐÚNG", "Full-cq", "B2cut-cq")], ids, corrected=len(splits) == 2))
        steps(t, ids, configs)
        print("  mô tả, p chưa hiệu chỉnh:")
        show(rows(t, [("thêm câu hỏi", "P(đủ)", "Full", "Full-cq"), ("pipeline / cắt ngắn", "P(đủ)", "Full-cq", "B2cut-cq"),
                      ("chia tầng, có câu hỏi", "ĐÚNG", "A2-cq", "Full-cq"), ("chia tầng, có câu hỏi", "P(đủ)", "A2-cq", "Full-cq"),
                      ("thêm câu hỏi, phẳng", "ĐÚNG", "A2", "A2-cq"), ("thêm câu hỏi, phẳng", "P(đủ)", "A2", "A2-cq"),
                      ("đoạn thô / có câu hỏi", "ĐÚNG", "B2", "Full-cq"), ("đoạn thô / có câu hỏi", "P(đủ)", "B2", "Full-cq")], ids))


def gold_ranks(split: str, file: str) -> dict[str, int | None]:
    """question_idx -> hạng của đoạn đúng trong 5 đoạn B2."""
    chunks = defaultdict(list)
    for c in read_jsonl(Path("data/chunks.jsonl")):
        chunks[c["url"]].append(c)
    ctx = {r["question_idx"]: r["chunk_ids"] for r in read_jsonl(OUT / f"B2_{split}.jsonl")}
    return {q["question_idx"]: gold_rank(ctx[q["question_idx"]], gold_chunk_ids(q, chunks[q["article_url"]]))
            for q in read_jsonl(Path("data") / file)}


def block_r() -> None:
    """GĐ6(3) khối R (mục 3): câu mới có đoạn đúng ở hạng 2–5."""
    print("\nNhóm R. Đoạn đúng ở hạng 2–5; R1, R2, R3 đặt trước")
    keys = [("ĐÚNG", "B2"), ("ĐÚNG", "B2cut"), ("ĐÚNG", "Full"), ("P(đủ)", "B2cut"), ("P(đủ)", "Full")]
    t = {k: load(*k, "hard") for k in keys}
    if None in t.values():
        print("  chưa đủ nhãn:", [k for k, v in t.items() if v is None])
        return
    pairs = [("R1 đoạn thô / pipeline", "ĐÚNG", "Full", "B2"), ("R2 pipeline / cắt ngắn", "ĐÚNG", "Full", "B2cut"),
             ("R3 cắt đoạn thô", "ĐÚNG", "B2", "B2cut")]
    suff = [("pipeline / cắt ngắn", "P(đủ)", "Full", "B2cut")]
    rank, ids = gold_ranks("hard", "hard_500.jsonl"), list(t["ĐÚNG", "Full"])
    assert set(rank) == set(ids) and set(rank.values()) <= {2, 3, 4, 5}
    show(rows(t, pairs, ids, corrected=True))
    print("  mô tả, p chưa hiệu chỉnh:")
    show(rows(t, suff, ids))
    show_groups(t, pairs + suff, {"hạng 2": [q for q in ids if rank[q] == 2], "hạng 3–5": [q for q in ids if rank[q] > 2]})
    topic = {r["question_idx"]: r["topic"] for r in read_jsonl(OUT / "Full_hard.jsonl")}
    show_groups(t, pairs, {k: [q for q in ids if topic[q] == k] for k in sorted(set(topic.values()))})
    old = {s: gold_ranks(s, f) for s, f in (("test", "test_400.jsonl"), ("fresh", "fresh_200.jsonl"))}
    for k in keys:
        for s, r in old.items():
            t[k] |= {q: v for q, v in load(*k, s).items() if rank_group(r[q]) == "hạng 2–5"}
    both = list(t["ĐÚNG", "Full"])
    show_groups(t, pairs + suff, {"gộp với câu cũ ở hạng 2–5": both})


def main() -> None:
    bad = set(json.loads((OUT / "qa_errors_final.json").read_text(encoding="utf-8")))
    block_k(bad)
    block_two("200 câu mới, Qwen2.5-7B", "F", "fresh", by_topic=True)
    block_two("ViHERMES 160 câu; B2 = Raw, B2cut = RawCut", "V", "vihermes", by_topic=True)
    block_two("200 câu mới, model thứ hai cho mọi bước LLM", "M", "fresh", tag="-llama")
    block_g()
    block_x()
    block_c()
    block_q()
    block_r()
    print("\nKiểu không đủ:")
    for c, s in (("A1cut", "fresh"), ("A2", "fresh"), ("Full", "fresh"), ("Full", "vihermes")):
        path = OUT / "sufficiency" / f"{c}_{s}.jsonl"
        if path.exists():
            print(f"  {c}_{s}: {dict(Counter(r['loai'] for r in read_jsonl(path) if r['label'] != 'DU'))}")


if __name__ == "__main__":
    main()
