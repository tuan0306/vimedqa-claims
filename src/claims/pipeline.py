"""Pipeline CLAIMS, phần gọi LLM theo lô: S1 (tách claim theo đoạn) và S2 (tách triple theo claim).

Đặc tả: docs/giai_doan_2/README.md (bước S1, S2; quyết định 1–4). Mỗi bước là MỘT lần llm.generate() cho mọi đoạn
hoặc mọi claim của lượt chạy, để vLLM batch; cache của src/llm.py lo việc dùng lại giữa các lượt và các cấu hình.
Phần GPU không phải LLM (S3: vector bge-m3, điểm reranker) nằm ở scripts/run_claims.py.
"""

from __future__ import annotations

import unicodedata

from src.claims.parse import (
    parse_claims,
    parse_entities,
    parse_gleaning,
    parse_relation,
    parse_triple,
    rule_triple,
)
from src.prompts import (
    CLAIM_MAX_TOKENS,
    GLEAN_MAX_TOKENS,
    TRIPLE_MAX_TOKENS,
    claim_prompt,
    entity_prompt,
    glean_prompt,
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
