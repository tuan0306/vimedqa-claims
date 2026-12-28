"""GĐ6: dựng ngữ cảnh khối K từ file đồ thị rồi sinh câu trả lời, mọi cấu hình trong cùng một lượt vLLM.

    python -m scripts.run_contexts --split test --check                       # local: ba phép kiểm của T3, không gọi LLM
    python -m scripts.run_contexts --split val --limit 20                     # chạy thử (GPU)
    python -m scripts.run_contexts --split test --configs B2 B2cut A1cut TreeCut LayerCut Full --shard 0/2
    python -m scripts.run_contexts --split multihop --configs A1 A1cut TreeCut LayerCut A2 B2cut   # khối G, eval 120
    python -m scripts.run_contexts --split fresh --in-dir outputs/llama --no-a2 --tag=-llama --model ...   # khối M

Đầu vào: <in-dir>/graphs/{Full,A2}_<split>.jsonl và file truy xuất trong data-dir. Multi-hop đọc Fullg, đoạn của B2g, chỉ
120 câu eval, và gọi LLM để tóm tắt phẳng A2 trên đúng cây của Fullg (ghi thêm graphs/A2g_multihop_eval.jsonl).
--question-aware (GĐ6(3) khối Q): tóm tắt lại bằng prompt có câu hỏi, trên đúng claim, claim gốc và cây của file đồ thị đã lưu;
L tính theo hai bản tóm tắt mới; ghi A2-cq, B2cut-cq, Full-cq và graphs/{Full,A2}-cq_<split>.jsonl.
ViHERMES đọc Full-10 và B2-10 (câu có hơn 5 đoạn), dùng prompt trả lời đủ ý.
Ghi <out-dir>/<cấu hình>[-gd6][tag]_<split>.jsonl, cùng trường với baseline. -gd6: cấu hình đã có số chính thức ở val, test
được sinh lại trong lượt này, vì vLLM không tất định theo lô; chỉ dùng để so với cấu hình mới.
"""

from __future__ import annotations

import argparse
import json
import logging
import statistics
from pathlib import Path

from scripts.run_baseline import MAX_MODEL_LEN, build_rows
from scripts.run_claims import S49_VLLM_MEM, AuxModels, load_questions
from src.claims.pipeline import build_context, flat_summaries, layer_summaries
from src.contexts import CLAIM_CUTS, build_contexts, graph_state, tree_claims, tree_plans
from src.data import QUESTION_FILES, read_jsonl, write_jsonl
from src.llm import CJK_TEXT, DEFAULT_MODEL, LLM
from src.prompts import ANSWER_MAX_TOKENS, FULL_ANSWER_MAX_TOKENS, answer_prompt

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

CONFIGS = ("B2", "B2cut", "A1", "A1cut", "TreeCut", "LayerCut", "A2", "Full")
RERUN = ("B2", "A1", "A2", "Full")  # đã có số chính thức ở val, test
QUESTION_CONFIGS = ("B2cut", "A2", "Full")  # --question-aware: ba cấu hình có ngữ cảnh mới
SOURCES = {"multihop": ("B2g", "Fullg"), "vihermes": ("B2-10", "Full-10")}  # tập -> (cấu hình đoạn thô, đồ thị)
MULTIHOP_SPLIT = Path("docs/giai_doan_3/multihop_split.json")


def out_name(config: str, split: str, tag: str = "", question_aware: bool = False) -> str:
    """Tên cấu hình trong file ra: B2gcut, A1cutg, ... ở multi-hop; -gd6 cho cấu hình sinh lại ở val, test."""
    if question_aware:
        return config + "-cq" + tag
    if split == "multihop":
        return {"B2": "B2g", "B2cut": "B2gcut"}.get(config, config + "g") + tag
    return config + ("-gd6" if split in ("val", "test") and config in RERUN else "") + tag


def load(args) -> tuple[list[dict], list[dict], list[str], list[dict]]:
    """(câu hỏi, trạng thái đồ thị, ngữ cảnh đoạn thô, file đồ thị), cùng thứ tự câu."""
    questions = load_questions(args.data_dir, args.split, args.limit)
    if args.split == "multihop":
        keep = set(json.loads(MULTIHOP_SPLIT.read_text(encoding="utf-8"))["eval"])
        questions = [q for q in questions if q["question_idx"] in keep]
    i, n = map(int, args.shard.split("/"))
    questions = questions[i::n]
    raw_config, graph_name = SOURCES.get(args.split, ("B2", "Full"))
    suffix = f"_n{args.limit}" if args.limit and args.graphs_limited else ""
    by_q = lambda name: {r["question_idx"]: r for r in read_jsonl(  # noqa: E731
        args.in_dir / "graphs" / f"{name}_{args.split}{suffix}.jsonl")}
    graphs = by_q(graph_name)
    flat = {q: g["summaries"] for q, g in by_q("A2").items()} if args.use_a2 and args.split != "multihop" else {}
    graphs = [graphs[q["question_idx"]] for q in questions]
    raw = [r["context"] for r in build_rows([raw_config], questions, args.data_dir, args.split)]
    return questions, [graph_state(g, flat.get(g["question_idx"])) for g in graphs], raw, graphs


def summarize_with_question(llm, questions: list[dict], graphs: list[dict], states: list[dict], aux) -> None:
    """Khối Q: thay hai bản tóm tắt của mỗi trạng thái bằng bản mà prompt có câu hỏi (cả lúc nén cụm)."""
    for q, g, s in zip(questions, graphs, states):
        s.update(question=q["question"], plans=tree_plans(g))
    layer_summaries(llm, states, aux.n_tokens, aux.embed, aux.rerank, question_aware=True)
    flat_summaries(llm, states, question_aware=True)


def check(states: list[dict], contexts: list[dict], split: str, stored: Path) -> None:
    """Ba phép kiểm của T3: (1) ngữ cảnh dựng lại trùng ngữ cảnh đã lưu của cấu hình đã khóa; (2) cấu hình mới không dài
    quá L; (3) claim của TreeCut, LayerCut nằm trong cây."""
    for c in RERUN:
        name = out_name(c, split).removesuffix("-gd6")
        path = stored / f"{name}_{split}.jsonl"
        if c in contexts[0] and path.exists():
            old = {r["question_idx"]: r["context"] for r in read_jsonl(path)}
            same = sum(old[s["question_idx"]] == x[c] for s, x in zip(states, contexts))
            print(f"(1) {name:5} trùng ngữ cảnh đã lưu {same}/{len(states)}")
            assert same == len(states)
    ok = [(s, x) for s, x in zip(states, contexts) if x["Full"] is not None]
    limits = [min(len(x[c]) for c in ("A2", "Full") if c in x) for _, x in ok]
    for c in (*CLAIM_CUTS, "B2cut"):
        over = sum(len(x[c]) > lim for (_, x), lim in zip(ok, limits))
        print(f"(2) {c:8} vượt L {over}/{len(ok)}, độ dài trung vị {statistics.median(len(x[c]) for _, x in ok):.1f}")
    print(f"    L trung vị {statistics.median(limits):.1f}; câu không có claim {len(states) - len(ok)}; "
          f"A1cut = TreeCut {sum(x['A1cut'] == x['TreeCut'] for _, x in ok)}")
    for c in ("TreeCut", "LayerCut"):
        for s, x in ok:
            inside = {s["by_id"][i]["text"].strip() for i in tree_claims(s)}
            assert {p.split("] ", 1)[1] for p in x[c].split("\n\n[")} <= inside, (c, s["question_idx"])
        print(f"(3) {c:8} mọi claim nằm trong cây: {len(ok)}/{len(ok)}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--split", choices=list(QUESTION_FILES), required=True)
    p.add_argument("--configs", nargs="+", choices=CONFIGS, default=list(CONFIGS))
    p.add_argument("--data-dir", type=Path, default=Path("data"))
    p.add_argument("--in-dir", type=Path, default=Path("outputs"), help="Nơi có graphs/ (đầu ra của run_claims)")
    p.add_argument("--out-dir", type=Path, default=Path("outputs"))
    p.add_argument("--cache", type=Path, default=Path("outputs/llm_cache_gd6.sqlite"))
    p.add_argument("--model", default=DEFAULT_MODEL)
    p.add_argument("--tensor-parallel", type=int, default=1, help="Trải model lên N GPU (14B không vừa một T4); không dùng cùng --shard")
    p.add_argument("--no-a2", dest="use_a2", action="store_false", help="Không có A2: L tính theo Full (khối V, M)")
    p.add_argument("--tag", default="", help="Thêm vào tên cấu hình, vd -llama")
    p.add_argument("--limit", type=int, help="Chỉ chạy N câu (seed 42, giống run_claims)")
    p.add_argument("--graphs-limited", action="store_true", help="File đồ thị cũng là lượt thử (_n<limit>)")
    p.add_argument("--shard", default="0/1", help="i/n: câu thứ i, i+n, ... (mỗi GPU một phần); ghi hậu tố _s<i>")
    p.add_argument("--question-aware", action="store_true", help="Khối Q: tóm tắt lại bằng prompt có câu hỏi")
    p.add_argument("--check", action="store_true", help="Chỉ dựng và kiểm ngữ cảnh, không gọi LLM")
    args = p.parse_args()

    if args.question_aware:
        if args.check or args.split == "multihop" or not args.use_a2:
            p.error("--question-aware không dùng cùng --check, --no-a2, --split multihop")
        if args.configs == list(CONFIGS):
            args.configs = list(QUESTION_CONFIGS)
        if set(args.configs) - set(QUESTION_CONFIGS):
            p.error(f"--question-aware chỉ có {QUESTION_CONFIGS}")

    questions, states, raw, graphs = load(args)
    multihop = args.split == "multihop"
    if multihop:
        args.use_a2 = False  # L theo Fullg (README 3.1); A2g tóm tắt bên dưới, không tham gia tính L
    # Khối Q nén cụm cần bge-m3 và reranker cạnh vLLM trên cùng GPU, như S4-S9 của run_claims
    memory = {"gpu_memory_utilization": S49_VLLM_MEM} if args.question_aware else {}
    llm = None if args.check else LLM(args.model, cache_path=args.cache, max_model_len=MAX_MODEL_LEN,
                                      tensor_parallel_size=args.tensor_parallel, **memory)
    if args.question_aware:
        summarize_with_question(llm, questions, graphs, states, AuxModels(args.model))
    contexts = [build_contexts(s, r, args.use_a2) for s, r in zip(states, raw)]
    if args.check:
        check(states, contexts, args.split, args.in_dir)
        return
    shard, n_shards = map(int, args.shard.split("/"))
    suffix = ("_eval" if multihop else "") + (f"_n{args.limit}" if args.limit else "") + (f"_s{shard}" if n_shards > 1 else "")
    if multihop and "A2" in args.configs:
        flat_summaries(llm, states)
        for s, x in zip(states, contexts):
            x["A2"] = build_context(s, "A2", "")
        write_jsonl([g | {"config": "A2g", "summaries": s["flat_summaries"], "compressed": False}
                     for g, s in zip(graphs, states)], args.out_dir / "graphs" / f"A2g_{args.split}{suffix}.jsonl")
    if args.question_aware:
        for c, field in (("Full", "summaries"), ("A2", "flat_summaries")):
            name = out_name(c, args.split, args.tag, True)
            write_jsonl([g | {"config": name, "summaries": s[field], "compressed": c == "Full" and s["compressed"]}
                         for g, s in zip(graphs, states)], args.out_dir / "graphs" / f"{name}_{args.split}{suffix}.jsonl")
    missing = [c for c in args.configs if c not in contexts[0]]
    if missing:
        p.error(f"không có ngữ cảnh cho {missing} (dùng --no-a2 thì bỏ A2 khỏi --configs)")

    full = args.split == "vihermes"
    jobs = [(c, i) for i in range(len(questions)) for c in args.configs]
    preds = llm.generate([answer_prompt(questions[i]["question"], contexts[i][c], full) for c, i in jobs],
                         max_tokens=FULL_ANSWER_MAX_TOKENS if full else ANSWER_MAX_TOKENS)
    for config in args.configs:
        name = out_name(config, args.split, args.tag, args.question_aware)
        rows = [{"question_idx": q["question_idx"], "topic": q["topic"], "question": q["question"], "reference": q["answer"],
                 "config": name, "chunk_ids": graphs[i]["chunk_ids"], "context": contexts[i][config], "prediction": pr.strip()}
                for (c, i), pr in zip(jobs, preds) if c == config for q in [questions[i]]]
        write_jsonl(rows, args.out_dir / f"{name}_{args.split}{suffix}.jsonl")
        log.info("%-14s %d câu | ngữ cảnh trung vị %.0f ký tự, trả lời trung vị %.0f | rỗng %d, CJK %d", name, len(rows),
                 statistics.median(len(r["context"] or "") for r in rows),
                 statistics.median(len(r["prediction"]) for r in rows), sum(not r["prediction"] for r in rows),
                 sum(bool(CJK_TEXT.search(r["prediction"])) for r in rows))
    log.info("Cache: %s", llm.usage())


if __name__ == "__main__":
    main()
