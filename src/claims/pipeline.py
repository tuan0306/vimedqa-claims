"""Pipeline CLAIMS theo lô: S1 (claim theo đoạn), S2 (triple theo claim), S4–S9 (đồ thị, tóm tắt, trả lời).

Đặc tả: docs/giai_doan_2/README.md (bước S1–S9; quyết định 1–7). Mỗi bước LLM là MỘT lần llm.generate() cho mọi đơn vị
của lượt chạy, để vLLM batch; S8 là vòng lặp theo độ sâu, mỗi vòng một lần gọi (cộng các lần nén KMeans của vòng đó).
Cache của src/llm.py lo việc dùng lại giữa các lượt và các cấu hình.

Model không phải LLM được truyền vào dưới dạng hàm, nên mọi hàm ở đây chạy và test được ở local:
    embed(texts) -> np.ndarray     vector bge-m3 đã chuẩn hóa L2, mỗi văn bản một dòng
    rerank(pairs) -> list[float]   điểm bge-reranker-v2-m3 cho từng cặp (câu hỏi, văn bản)
    n_tokens(text) -> int          số token theo tokenizer của Qwen (ngưỡng nén 2.000 token, quyết định 5)
scripts/run_claims.py nạp model thật (S3 và S4–S9).
"""

from __future__ import annotations

import math
import unicodedata
from collections.abc import Callable

import numpy as np

from src.baselines import MAX_CONTEXT_CHARS
from src.claims.graph import (
    build_graph,
    claim_neighbors,
    cluster_entities,
    graph_record,
    merge_duplicate_claims,
    plan_to_layers,
    select_claims_of_interest,
    summary_plan,
    top_claims,
)
from src.claims.parse import (
    parse_claims,
    parse_entities,
    parse_gleaning,
    parse_relation,
    parse_triple,
    rule_triple,
)
from src.prompts import (
    ANSWER_MAX_TOKENS,
    CLAIM_MAX_TOKENS,
    COI_MAX_TOKENS,
    FLAT_MAX_TOKENS,
    GLEAN_MAX_TOKENS,
    LAYER_MAX_TOKENS,
    TRIPLE_MAX_TOKENS,
    answer_prompt,
    claim_prompt,
    coi_prompt,
    entity_prompt,
    flat_prompt,
    format_context,
    glean_prompt,
    layer_prompt,
    relation_prompt,
    triple_fix_prompt,
    triple_prompt,
)

VARIANTS = ("T", "noT")
TRIPLE_SOURCES = ("p6", "6a", "6b", "rule")
_SENTENCE_END = (".", "!", "?", ")", '"', "”")


def _drop_cut_claim(claims: list[str], output: str, n_out: int | None, max_tokens: int) -> tuple[list[str], bool]:
    """Output dừng vì chạm max_tokens thì claim cuối có thể bị cắt giữa câu: bỏ nó nếu nó nằm ở cuối output và không
    kết thúc như một câu. Trả về (claim, có bị cắt không). Ý bị bỏ vẫn còn trong đoạn, lượt tách bổ sung lấy lại."""
    cut = n_out is not None and n_out >= max_tokens
    if cut and claims and output.rstrip().endswith(claims[-1]) and not claims[-1].endswith(_SENTENCE_END):
        return claims[:-1], True
    return claims, cut


def extract_claims(llm, chunks: list[dict], variants: tuple[str, ...] = VARIANTS) -> dict[str, dict[str, dict]]:
    """S1: Prompt 1 rồi đúng một lượt Prompt 2 (quyết định 3) cho mọi đoạn và mọi bản prompt.

    Trả về {variant: {chunk_id: {"chunk_id", "claims", "n_p1", "truncated_p1", "truncated_p2"}}}. claims là claim của
    Prompt 1 nối với claim mới của Prompt 2, bỏ claim trùng hệt (giữ thứ tự).
    """
    jobs = [(v, c) for v in variants for c in chunks]
    p1 = [claim_prompt(c, v) for v, c in jobs]
    out1 = llm.generate(p1, max_tokens=CLAIM_MAX_TOKENS)
    tok1 = llm.token_counts(p1, max_tokens=CLAIM_MAX_TOKENS)
    first = [_drop_cut_claim(parse_claims(o), o, t and t[1], CLAIM_MAX_TOKENS) for o, t in zip(out1, tok1)]

    p2 = [glean_prompt(c, cl, v) for (v, c), (cl, _) in zip(jobs, first)]
    out2 = llm.generate(p2, max_tokens=GLEAN_MAX_TOKENS)
    tok2 = llm.token_counts(p2, max_tokens=GLEAN_MAX_TOKENS)

    result: dict[str, dict[str, dict]] = {v: {} for v in variants}
    for (v, c), (cl, cut1), o, t in zip(jobs, first, out2, tok2):
        extra, cut2 = _drop_cut_claim(parse_gleaning(o), o, t and t[1], GLEAN_MAX_TOKENS)
        result[v][c["chunk_id"]] = {
            "chunk_id": c["chunk_id"],
            "claims": list(dict.fromkeys(cl + extra)),
            "n_p1": len(cl),
            "truncated_p1": cut1,
            "truncated_p2": cut2,
        }
    return result


def extract_triples(llm, claims: list[str], keyword_of: dict[str, str]) -> dict[str, dict]:
    """S2: một triple cho mỗi claim (khóa theo văn bản claim), thử lần lượt Prompt 6 → 6A → 6B-1 rồi 6B-2 → luật cuối.

    keyword_of: claim -> keyword của bài chứa đoạn nguồn đầu tiên (luật cuối, quyết định 4).
    Trả về {claim: {"claim", "subject", "predicate", "object", "source"}}, source thuộc TRIPLE_SOURCES.
    """
    claims = list(dict.fromkeys(claims))
    out: dict[str, dict] = {}

    def keep(claim: str, triple: tuple[str, str, str], source: str) -> None:
        out[claim] = {"claim": claim, "subject": triple[0], "predicate": triple[1], "object": triple[2],
                      "source": source}

    raw6 = llm.generate([triple_prompt(c) for c in claims], max_tokens=TRIPLE_MAX_TOKENS)
    failed = []
    for c, o in zip(claims, raw6):
        t = parse_triple(o)
        keep(c, t, "p6") if t else failed.append((c, o))

    if failed:
        raw6a = llm.generate([triple_fix_prompt(c, o) for c, o in failed], max_tokens=TRIPLE_MAX_TOKENS)
        still = []
        for (c, _), o in zip(failed, raw6a):
            t = parse_triple(o)
            keep(c, t, "6a") if t else still.append(c)
        failed = still

    if failed:
        ents = [parse_entities(o) for o in llm.generate([entity_prompt(c) for c in failed], max_tokens=TRIPLE_MAX_TOKENS)]
        with_ents = [(c, e) for c, e in zip(failed, ents) if e]
        rels = llm.generate([relation_prompt(c, e1, e2) for c, (e1, e2) in with_ents], max_tokens=TRIPLE_MAX_TOKENS)
        for (c, (e1, e2)), o in zip(with_ents, rels):
            pred = parse_relation(o)
            if pred:
                keep(c, (e1, pred, e2), "6b")
        failed = [c for c in failed if c not in out]

    for c in failed:
        keep(c, rule_triple(keyword_of[c]), "rule")
    return {c: out[c] for c in claims}


def question_claims(chunk_ids: list[str], claims_of: dict[str, dict]) -> list[dict]:
    """Claim của một câu hỏi: theo thứ hạng đoạn, rồi theo thứ tự trong đoạn (thứ tự quyết định 6 dùng để chọn claim
    đại diện khi gộp trùng). Chưa gộp trùng: việc đó thuộc src/claims/graph.py (P10)."""
    return [{"text": t, "chunk_id": cid} for cid in chunk_ids for t in claims_of[cid]["claims"]]


def keyword_rate(claims: list[str], keyword: str) -> float | None:
    """Tỉ lệ claim có nêu keyword của bài (NFC, chữ thường): một số đo tự động cho quyết định T hay không-T."""
    if not claims:
        return None
    kw = unicodedata.normalize("NFC", keyword).lower().strip()
    return sum(kw in unicodedata.normalize("NFC", c).lower() for c in claims) / len(claims)


# --- S4–S9: đồ thị theo câu hỏi, claim of interest, tóm tắt theo tầng, ngữ cảnh và câu trả lời -----------------------

CONFIGS = ("A1", "A2", "Full", "H")
GRAPH_CONFIGS = ("A2", "Full")  # có file đồ thị; H dùng chung đồ thị và tóm tắt với Full, A1 không dựng đồ thị
CLAIM_DEDUP_THRESHOLD = 0.95  # quyết định 6
ENTITY_THRESHOLD = 0.8  # bài báo mục 3.2
TOP_K_CLAIMS = 10  # bài báo mục 3.3
COMPRESS_TOKENS = 2000  # quyết định 5 (phụ lục A.5 của bài báo)
TOKENS_PER_CLUSTER = 1500
COMPRESS_ROUNDS = 3
CLUSTER_MAX_TOKENS = 512
# Cách xếp hạng claim of interest (S6). trial: theo điểm reranker của tóm tắt thử, đúng bài báo mục 3.3 (Full).
# s3: theo điểm reranker claim–câu hỏi của S3, bỏ S5–S6 (Full-q, cải tiến của nhóm; lý do: experiment_plan.md, mốc 17/12).
COI_RANKS = ("trial", "s3")

Embed = Callable[[list[str]], np.ndarray]
Rerank = Callable[[list[tuple[str, str]]], list[float]]
NTokens = Callable[[str], int]


def config_name(config: str, top: int | str, variant: str, coi_rank: str = "trial") -> str:
    """Tên cấu hình trong tên file và trường config: thêm -10 với top-10 (Full-10), g với đoạn của B2g (Fullg),
    -noT với bản không-T (Full-noT),
    -q khi claim of interest xếp theo điểm S3 (Full-q, H-q). A1 không dùng claim of interest nên không có -q."""
    q = "-q" if coi_rank == "s3" and config != "A1" else ""
    return config + {10: "-10", "g": "g"}.get(top, "") + ("-noT" if variant == "noT" else "") + q


def _num(claim_id: str) -> int:
    return int(claim_id[1:])  # claim_id = c<số> (P10_graph.md)


def _ranked_texts(state: dict, ids) -> list[str]:
    """Văn bản claim theo điểm reranker claim–câu hỏi giảm dần; hòa thì theo thứ tự xuất hiện."""
    by_id = state["by_id"]
    return [by_id[i]["text"] for i in sorted(ids, key=lambda i: (-by_id[i]["score"], _num(i)))]


def _fit(texts: list[str], budget: int) -> list[str]:
    """Giữ các văn bản đầu (đã xếp ưu tiên) khi tổng độ dài còn trong budget ký tự; luôn giữ văn bản đầu tiên.
    Cùng cách cắt với baseline (src/baselines.py::select_passages bỏ đoạn hạng thấp nhất tới khi vừa)."""
    out, total = [], 0
    for t in texts:
        if out and total + len(t) > budget:
            break
        out.append(t)
        total += len(t)
    return out


def build_question_graph(row: dict, triple_of: dict[str, dict], claim_vec: Embed, entity_vec: Embed) -> dict:
    """S4: gộp claim trùng (quyết định 6), gộp thực thể (UPGMA 0,8), dựng đồ thị, láng giềng 1-hop, top-10 claim.

    row: một dòng question_claims_*.jsonl của S3 (question_idx, question, chunk_ids, claims [{text, chunk_id, score}]
    theo hạng đoạn rồi thứ tự trong đoạn). claim_vec, entity_vec: tra vector bge-m3 S3 đã tính, theo văn bản.
    Claim đại diện của một nhóm trùng là claim xuất hiện đầu tiên: văn bản, triple và điểm lấy từ nó; sources gồm mọi
    đoạn của nhóm theo thứ hạng đoạn. claim_id = c<mã nhóm>, nhóm đánh số theo lần xuất hiện đầu.
    Trả về trạng thái của câu hỏi (dict), các bước sau ghi thêm trường vào đó.
    """
    raw = row["claims"]
    texts = [c["text"] for c in raw]
    groups = merge_duplicate_claims(texts, claim_vec(texts) if texts else np.empty((0, 1)), CLAIM_DEDUP_THRESHOLD)
    claims: list[dict] = []
    for c, g in zip(raw, groups):
        if g == len(claims):  # mã nhóm đánh theo lần xuất hiện đầu, nên đây là claim đầu tiên của nhóm g
            t = triple_of[c["text"]]
            claims.append({"claim_id": f"c{g}", "text": c["text"], "sources": [c["chunk_id"]],
                           "subject": t["subject"], "predicate": t["predicate"], "object": t["object"],
                           "triple_source": t["source"], "score": c["score"]})
        elif c["chunk_id"] not in claims[g]["sources"]:
            claims[g]["sources"].append(c["chunk_id"])

    names = list(dict.fromkeys(n for c in claims for n in (c["subject"], c["object"])))
    ids = cluster_entities(names, entity_vec(names) if names else np.empty((0, 1)), ENTITY_THRESHOLD)
    graph = build_graph(claims, dict(zip(names, ids)))
    return {
        "question_idx": row["question_idx"], "question": row["question"], "chunk_ids": row["chunk_ids"],
        "n_raw_claims": len(raw), "claims": claims, "by_id": {c["claim_id"]: c for c in claims},
        "nodes": graph["nodes"], "edges": graph["edges"], "neighbors": claim_neighbors(graph),
        "top_claims": top_claims({c["claim_id"]: c["score"] for c in claims}, TOP_K_CLAIMS),
    }


def trial_summaries(llm, states: list[dict]) -> None:
    """S5: tóm tắt thử (Prompt 4) cho mỗi claim trong top-10 cùng láng giềng 1-hop của nó; mọi câu một lần gọi.

    Láng giềng xếp theo điểm reranker giảm dần và cắt ở MAX_CONTEXT_CHARS, để claim chạm vào một nút trung tâm (nối hàng
    trăm claim) vẫn vừa max_model_len. Claim không có láng giềng nhận dòng đánh dấu (quyết định 7, trong coi_prompt).
    Ghi state["trials"]: claim_id -> tóm tắt thử.
    """
    jobs = [(s, cid) for s in states for cid in s["top_claims"]]
    prompts = [coi_prompt(s["question"], s["by_id"][cid]["text"],
                          _fit(_ranked_texts(s, s["neighbors"][cid]), MAX_CONTEXT_CHARS)) for s, cid in jobs]
    outs = llm.generate(prompts, max_tokens=COI_MAX_TOKENS)
    for s in states:
        s["trials"] = {}
    for (s, cid), o in zip(jobs, outs):
        s["trials"][cid] = o.strip()


def choose_claims_of_interest(states: list[dict], rerank: Rerank | None, by: str = "trial") -> None:
    """S6: xếp lại top-10 claim. S7: bỏ claim là láng giềng 1-hop của claim đã giữ (graph.select_claims_of_interest) và
    lập kế hoạch tóm tắt theo tầng (graph.summary_plan) cho mỗi claim giữ lại.

    by="trial" (Full, bài báo): chấm tóm tắt thử của S5 với câu hỏi bằng reranker; tóm tắt thử rỗng thì chấm trên văn
    bản claim, để claim vẫn được xếp hạng. by="s3" (Full-q): dùng điểm claim–câu hỏi của S3, không cần S5 và reranker.
    Ghi state["coi_scores"], state["claims_of_interest"] (theo thứ hạng) và state["plans"].
    """
    if by not in COI_RANKS:
        raise ValueError(f"Cách xếp hạng claim of interest không hợp lệ: {by}")
    jobs = [(s, cid) for s in states for cid in s["top_claims"]]
    if by == "s3":
        scores = [s["by_id"][cid]["score"] for s, cid in jobs]
    else:
        scores = rerank([(s["question"], s["trials"][cid] or s["by_id"][cid]["text"]) for s, cid in jobs]) if jobs else []
    for s in states:
        s["coi_scores"] = {}
    for (s, cid), x in zip(jobs, scores):
        s["coi_scores"][cid] = round(float(x), 6)
    for s in states:
        ranked = sorted(s["coi_scores"], key=lambda c: (-s["coi_scores"][c], _num(c)))
        s["claims_of_interest"] = select_claims_of_interest(ranked, s["neighbors"])
        s["plans"] = {k: summary_plan(s["neighbors"], k) for k in s["claims_of_interest"]}


def _block(summaries: list[str]) -> str:
    """Đúng phần {context_summaries} mà layer_prompt ghép, để đếm token đúng thứ đưa vào model."""
    return "\n".join(f"- {s.strip()}" for s in summaries if s.strip())


def compress_children(llm, items: list[tuple[str, str, list[str]]], n_tokens: NTokens, embed: Embed,
                      rerank: Rerank, question_aware: bool = False) -> tuple[list[list[str]], list[bool]]:
    """Nén KMeans (phụ lục A.5, quyết định 5) cho các mục (câu hỏi, claim hiện tại, tóm tắt con) có tóm tắt con dài quá
    COMPRESS_TOKENS.

    Mỗi vòng: k = min(n, max(2, trần(token / 1.500))) cụm trên vector bge-m3 (KMeans n_init=10, random_state=42); mỗi
    cụm tóm tắt bằng Prompt 5 với claim hiện tại (max_tokens 512). Tối đa 3 vòng; vẫn dài thì bỏ dần tóm tắt có điểm
    reranker (so với câu hỏi) thấp nhất tới khi vừa. Cụm chỉ một phần tử giữ nguyên: tóm tắt lại một văn bản không gộp
    được gì, chỉ thêm rủi ro mất chi tiết. Mọi lời gọi LLM (và bge-m3) của một vòng gom vào một lần gọi.
    Trả về (tóm tắt con sau nén, mục có bị nén không), cùng thứ tự với items.
    """
    from sklearn.cluster import KMeans

    cur = [list(ch) for _, _, ch in items]
    flags = [False] * len(items)

    def over() -> list[int]:
        return [i for i, ch in enumerate(cur) if len(ch) > 1 and n_tokens(_block(ch)) > COMPRESS_TOKENS]

    for _ in range(COMPRESS_ROUNDS):
        todo = over()
        if not todo:
            break
        vecs = embed([t for i in todo for t in cur[i]])
        plans, prompts, at = [], [], 0
        for i in todo:
            flags[i] = True
            n = len(cur[i])
            k = min(n, max(2, math.ceil(n_tokens(_block(cur[i])) / TOKENS_PER_CLUSTER)))
            labels = KMeans(n_clusters=k, n_init=10, random_state=42).fit_predict(vecs[at:at + n])
            at += n
            groups: dict[int, list[int]] = {}
            for x, lab in enumerate(labels):
                groups.setdefault(int(lab), []).append(x)  # cụm xếp theo phần tử đầu tiên của nó
            plans.append((i, list(groups.values())))
            prompts += [layer_prompt([cur[i][x] for x in g], items[i][1], items[i][0] if question_aware else None)
                        for g in groups.values() if len(g) > 1]
        outs = iter(llm.generate(prompts, max_tokens=CLUSTER_MAX_TOKENS))
        for i, groups in plans:
            new = []
            for g in groups:
                if len(g) == 1:
                    new.append(cur[i][g[0]])
                else:  # output rỗng: giữ nguyên các thành viên nối lại, không làm mất thông tin
                    new.append(next(outs).strip() or " ".join(cur[i][x] for x in g))
            cur[i] = new

    todo = over()
    if todo:
        scores = iter(rerank([(items[i][0], t) for i in todo for t in cur[i]]))
        for i in todo:
            sc = [next(scores) for _ in cur[i]]
            keep = list(range(len(cur[i])))
            while len(keep) > 1 and n_tokens(_block([cur[i][x] for x in keep])) > COMPRESS_TOKENS:
                keep.remove(min(keep, key=lambda x: (sc[x], -x)))  # điểm thấp nhất; hòa thì bỏ cái xếp sau
            cur[i] = [cur[i][x] for x in keep]
    return cur, flags


def layer_summaries(llm, states: list[dict], n_tokens: NTokens, embed: Embed, rerank: Rerank,
                    question_aware: bool = False) -> None:
    """S8: tóm tắt theo tầng, từ tầng ngoài cùng vào tới claim of interest (bài báo mục 3.3).

    Claim không có con: tóm tắt là chính văn bản claim (không gọi LLM). Claim có con: Prompt 5 với tóm tắt của các con
    (nén trước bằng compress_children nếu quá 2.000 token) và văn bản claim. Vòng t xử lý tầng thứ t tính từ ngoài vào
    của mọi (câu hỏi, claim of interest) trong một lần gọi; tầng t chỉ cần tầng t-1 của cùng kế hoạch nên thứ tự đúng.
    Mỗi kế hoạch có bộ nhớ tóm tắt riêng, nên một claim chỉ tóm tắt một lần trong một kế hoạch dù là con của nhiều claim.
    Ghi state["summaries"] (claim of interest -> tóm tắt) và state["compressed"].
    question_aware (GĐ6(3) khối Q): mọi prompt tóm tắt, kể cả lúc nén, có thêm câu hỏi.
    """
    jobs = [(s, s["plans"][k]) for s in states for k in s["claims_of_interest"]]
    memo: list[dict[str, str]] = [{} for _ in jobs]
    for s in states:
        s["summaries"], s["compressed"] = {}, False
    for depth in range(max((len(p) for _, p in jobs), default=0)):
        work = []  # (chỉ số kế hoạch, claim_id, tóm tắt các con)
        for j, (s, plan) in enumerate(jobs):
            if depth < len(plan):
                for cid, children in plan[depth]:
                    if children:
                        work.append((j, cid, [memo[j][c] for c in children]))
                    else:
                        memo[j][cid] = s["by_id"][cid]["text"]
        if not work:
            continue
        text = [jobs[j][0]["by_id"][cid]["text"] for j, cid, _ in work]
        kids, flags = compress_children(llm, [(jobs[j][0]["question"], t, ch) for (j, _, ch), t in zip(work, text)],
                                        n_tokens, embed, rerank, question_aware)
        outs = llm.generate([layer_prompt(ch, t, jobs[j][0]["question"] if question_aware else None)
                             for (j, _, _), ch, t in zip(work, kids, text)], max_tokens=LAYER_MAX_TOKENS)
        for (j, cid, _), t, o, f in zip(work, text, outs, flags):
            memo[j][cid] = o.strip() or t
            jobs[j][0]["compressed"] |= f
    for j, (s, plan) in enumerate(jobs):
        k = plan[-1][0][0]  # phần tử cuối của kế hoạch là [(claim of interest, con)]
        s["summaries"][k] = memo[j][k]


def flat_summaries(llm, states: list[dict], question_aware: bool = False) -> None:
    """A2: mỗi claim of interest tóm tắt MỘT lần (flat_prompt) từ mọi claim khác trong thành phần liên thông của nó, xếp
    theo điểm reranker giảm dần, cắt ở MAX_CONTEXT_CHARS. Cùng claim of interest, cùng tập claim và cùng giới hạn token
    ra với Full (FLAT_MAX_TOKENS = LAYER_MAX_TOKENS), nên A2 so với Full chỉ khác ở cấu trúc tầng. Claim of interest
    không có láng giềng: tóm tắt là chính nó, như Full. Ghi state["flat_summaries"]."""
    jobs = []
    for s in states:
        s["flat_summaries"] = {}
        for k in s["claims_of_interest"]:
            others = [c for layer in s["plans"][k][:-1] for c, _ in layer]
            if others:
                jobs.append((s, k, _fit(_ranked_texts(s, others), MAX_CONTEXT_CHARS)))
            else:
                s["flat_summaries"][k] = s["by_id"][k]["text"]
    outs = llm.generate([flat_prompt(s["by_id"][k]["text"], rel, s["question"] if question_aware else None)
                         for s, k, rel in jobs], max_tokens=FLAT_MAX_TOKENS)
    for (s, k, _), o in zip(jobs, outs):
        s["flat_summaries"][k] = o.strip() or s["by_id"][k]["text"]


def build_context(state: dict, config: str, top1_passage: str) -> str | None:
    """Ngữ cảnh đưa vào answer_prompt (README GĐ2, bảng cấu hình), đánh số như baseline (format_context); tổng độ dài
    các mục không quá MAX_CONTEXT_CHARS như baseline (bỏ mục xếp sau).

    A1: mọi claim (đã gộp trùng) theo điểm reranker giảm dần. A2, Full: tóm tắt (phẳng, theo tầng) của các claim of
    interest theo thứ hạng điểm tóm tắt thử. H: tóm tắt của Full rồi đoạn top-1 của B2 (đoạn luôn giữ, phần tóm tắt
    cắt cho vừa). Không có mục nào (mọi đoạn đều không tách được claim): None, tức prompt không ngữ cảnh như B0.
    """
    coi = state.get("claims_of_interest", [])
    if config == "A1":
        items = _fit(_ranked_texts(state, state["by_id"]), MAX_CONTEXT_CHARS)
    elif config == "A2":
        items = _fit([state["flat_summaries"][k] for k in coi], MAX_CONTEXT_CHARS)
    elif config == "Full":
        items = _fit([state["summaries"][k] for k in coi], MAX_CONTEXT_CHARS)
    elif config == "H":
        full = [state["summaries"][k] for k in coi]
        items = _fit(full, MAX_CONTEXT_CHARS - len(top1_passage)) if full else []
        items.append(top1_passage)
    else:
        raise ValueError(f"cấu hình CLAIMS không hợp lệ: {config!r}")
    return format_context(items) if items else None


def answer(llm, questions: list[str], contexts: list[str | None]) -> list[str]:
    """S9: answer_prompt dùng chung với baseline, mọi câu của mọi cấu hình trong một lần gọi."""
    outs = llm.generate([answer_prompt(q, c) for q, c in zip(questions, contexts)], max_tokens=ANSWER_MAX_TOKENS)
    return [o.strip() for o in outs]


def question_record(state: dict, config: str, split_config: str) -> dict:
    """Một dòng file đồ thị outputs/graphs/<cấu hình>_<split>.jsonl (P10_graph.md). config là A2 hoặc Full; với A2,
    summaries là tóm tắt phẳng và compressed luôn False. split_config là tên cấu hình đầy đủ (vd Full-10)."""
    flat = config == "A2"
    return graph_record(
        question_idx=state["question_idx"], config=split_config, chunk_ids=state["chunk_ids"],
        claims=state["claims"], nodes=state["nodes"], edges=state["edges"], top_claims_ids=state["top_claims"],
        coi_scores=state["coi_scores"], claims_of_interest=state["claims_of_interest"],
        layers={k: plan_to_layers(state["plans"][k]) for k in state["claims_of_interest"]},
        summaries=state["flat_summaries"] if flat else state["summaries"],
        compressed=False if flat else state["compressed"],
    )


def graph_shape(state: dict) -> dict:
    """Số đo hình dạng đồ thị cho mốc 17/12 (README GĐ2): bậc lớn nhất của nút (số claim chạm vào nút), số claim of
    interest, độ sâu và số claim ở tầng 1 của mỗi claim of interest, số claim trước và sau gộp trùng."""
    deg: dict[int, int] = {}
    for e in state["edges"]:
        for n in {e["u"], e["v"]}:
            deg[n] = deg.get(n, 0) + 1
    plans = state.get("plans", {})
    return {
        "raw_claims": state["n_raw_claims"], "claims": len(state["claims"]), "nodes": len(state["nodes"]),
        "edges": len(state["edges"]), "max_node_degree": max(deg.values(), default=0),
        "claims_of_interest": len(state.get("claims_of_interest", [])),
        "depth": [len(p) - 1 for p in plans.values()],
        "layer1": [len(p[-2]) if len(p) > 1 else 0 for p in plans.values()],
        "component": [sum(len(layer) for layer in p) for p in plans.values()],
        "compressed": state.get("compressed", False),
    }
