"""Khối K của GĐ6 (docs/giai_doan_6/README.md, mục 3): tách từng thao tác của tóm tắt nhiều tầng bằng các ngữ cảnh cùng
độ dài, dựng lại từ file đồ thị, không gọi LLM.

| Cấu hình | Nội dung (mọi cấu hình cắt trong L ký tự, tính cả phần đánh số)                                          |
|----------|----------------------------------------------------------------------------------------------------------|
| A1cut    | Mọi claim theo điểm reranker giảm dần                                                                     |
| TreeCut  | Như A1cut, chỉ claim nằm trong cây của ít nhất một claim gốc                                              |
| LayerCut | Claim trong cây: gốc trước, rồi tầng gần gốc tới xa gốc, luân phiên giữa các gốc, trong tầng theo số claim |
| B2cut    | Phần đầu ngữ cảnh đoạn thô, dừng ở ranh giới từ                                                            |

L = độ dài ngắn nhất trong các ngữ cảnh tóm tắt (A2, Full) của chính câu đó. Claim lấy từ trên xuống, dừng khi claim kế
tiếp sẽ vượt L; luôn giữ ít nhất một claim. Hàm thuần, không nạp model.
"""

from __future__ import annotations

from itertools import zip_longest

from src.claims.graph import claim_neighbors, plan_to_layers, summary_plan
from src.claims.pipeline import _num, _ranked_texts, build_context
from src.prompts import format_context

CLAIM_CUTS = ("A1cut", "TreeCut", "LayerCut")


def graph_state(graph: dict, flat: dict[str, str] | None = None) -> dict:
    """Trạng thái câu hỏi như src/claims/pipeline.py, dựng từ một dòng file đồ thị Full (P10_graph.md). flat: tóm tắt
    của A2 (trường summaries trong file đồ thị A2)."""
    return {"question_idx": graph["question_idx"], "by_id": {c["claim_id"]: c for c in graph["claims"]},
            "claims_of_interest": graph["claims_of_interest"], "summaries": graph["summaries"],
            "flat_summaries": flat or {},
            "plans": {k: [[(c, []) for c in layer] for layer in ls] for k, ls in graph["layers"].items()}}


def tree_plans(graph: dict) -> dict[str, list]:
    """Kế hoạch tóm tắt có con (graph.summary_plan), dựng lại từ cạnh của file đồ thị; phải trùng các tầng đã lưu."""
    neighbors = claim_neighbors(graph)
    plans = {k: summary_plan(neighbors, k) for k in graph["claims_of_interest"]}
    assert {k: plan_to_layers(p) for k, p in plans.items()} == graph["layers"], f"cây dựng lại khác file: {graph['question_idx']}"
    return plans


def tree_claims(state: dict) -> set[str]:
    return {c for plan in state["plans"].values() for layer in plan for c, _ in layer}


def layer_order(state: dict) -> list[str]:
    """Thứ tự của LayerCut: không dùng điểm claim-câu hỏi, vì prompt tóm tắt theo tầng cũng không thấy câu hỏi."""
    coi = state["claims_of_interest"]
    trees = [[[c for c, _ in layer] for layer in reversed(state["plans"][k])] for k in coi]  # tầng 0 là gốc
    order = list(coi)
    for d in range(1, max(map(len, trees), default=0)):
        layers = [sorted(t[d], key=_num) if d < len(t) else [] for t in trees]
        order += [c for turn in zip_longest(*layers) for c in turn if c is not None]
    return list(dict.fromkeys(order))


def fit_claims(texts: list[str], limit: int) -> list[str]:
    """Các claim đầu tiên mà ngữ cảnh đã đánh số không dài quá limit; luôn giữ claim đầu."""
    n = 1
    while n < len(texts) and len(format_context(texts[: n + 1])) <= limit:
        n += 1
    return texts[:n]


def cut_text(text: str, limit: int) -> str:
    """Phần đầu của văn bản, không quá limit ký tự, không cắt giữa từ (trừ khi từ đầu tiên đã dài quá limit)."""
    if len(text) <= limit:
        return text
    head = text[:limit]
    if not head[-1].isspace() and not text[limit].isspace() and len(head.split()) > 1:
        head = head.rsplit(None, 1)[0]
    return head.rstrip()


def build_contexts(state: dict, raw: str, use_a2: bool) -> dict[str, str | None]:
    """Ngữ cảnh của mọi cấu hình cho một câu. raw: ngữ cảnh đoạn thô (B2, B2g). use_a2=False: không có A2, L theo Full.
    Câu không tách được claim nào: mọi cấu hình dựng từ claim và B2cut đều None (không có L), như build_context."""
    out = {"B2": raw} | {c: build_context(state, c, "") for c in (("A1", "A2", "Full") if use_a2 else ("A1", "Full"))}
    if out["Full"] is None:
        return out | dict.fromkeys((*CLAIM_CUTS, "B2cut"))
    limit = min(len(out[c]) for c in ("A2", "Full") if c in out)
    ordered = {"A1cut": _ranked_texts(state, state["by_id"]), "TreeCut": _ranked_texts(state, tree_claims(state)),
               "LayerCut": [state["by_id"][c]["text"] for c in layer_order(state)]}
    return out | {c: format_context(fit_claims(t, limit)) for c, t in ordered.items()} | {"B2cut": cut_text(raw, limit)}
