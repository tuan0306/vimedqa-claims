"""Module đồ thị cục bộ của CLAIMS (P10).

Đặc tả: docs/giai_doan_2/P10_graph.md và docs/giai_doan_2/README.md (bước S4, S7).
Toàn bộ phần CPU từ lúc đã có claim, triple, vector (chuẩn hóa L2) và reranker,
đến lúc dựng đồ thị cục bộ, chọn claim of interest và lập kế hoạch tóm tắt theo tầng.
"""

from __future__ import annotations

from collections import Counter, deque
import unicodedata

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage

GRAPH_RECORD_FIELDS = (
    "question_idx",
    "config",
    "chunk_ids",
    "claims",
    "nodes",
    "edges",
    "top_claims",
    "coi_scores",
    "claims_of_interest",
    "layers",
    "summaries",
    "compressed",
)


def normalize_claim(text: str) -> str:
    """Chuẩn hóa văn bản claim/thực thể: NFC, chữ thường, gộp khoảng trắng, bỏ khoảng trắng và dấu chấm hai đầu."""
    normalized = unicodedata.normalize("NFC", text).lower()
    return " ".join(normalized.split()).strip(" .")


def _unit_rows(emb: np.ndarray, expected_n: int) -> np.ndarray:
    """Kiểm tra kích thước mảng vector (n, d) và chuẩn hóa L2 an toàn (giữ nguyên vector 0)."""
    arr = np.asarray(emb, dtype=np.float64)
    if expected_n == 0:
        return arr
    if arr.ndim != 2 or arr.shape[0] != expected_n:
        raise ValueError(f"emb phải có kích thước ({expected_n}, d), nhận {arr.shape}")
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    safe_norms = np.where(norms > 0.0, norms, 1.0)
    return arr / safe_norms


def merge_duplicate_claims(
    texts: list[str],
    emb: np.ndarray,
    threshold: float = 0.95,
) -> list[int]:
    """Gộp claim trùng trong MỘT câu hỏi bằng union-find (bắc cầu).

    Hai claim cùng nhóm nếu normalize_claim giống nhau HOẶC cosine(emb) > threshold.
    Trả về mã nhóm cho từng claim, đánh số 0, 1, 2... theo lần xuất hiện đầu tiên.
    """
    n = len(texts)
    if n == 0:
        return []
    unit = _unit_rows(emb, n)
    if n == 1:
        return [0]

    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    first_by_norm: dict[str, int] = {}
    for i, text in enumerate(texts):
        key = normalize_claim(text)
        if key in first_by_norm:
            union(first_by_norm[key], i)
        else:
            first_by_norm[key] = i

    sim = unit @ unit.T
    pairs = np.argwhere(np.triu(sim > threshold, k=1))
    for i, j in pairs:
        union(int(i), int(j))

    group_map: dict[int, int] = {}
    result: list[int] = []
    for i in range(n):
        root = find(i)
        if root not in group_map:
            group_map[root] = len(group_map)
        result.append(group_map[root])
    return result


def is_numeric_entity(name: str) -> bool:
    """True nếu hơn 50% số ký tự không phải khoảng trắng là chữ số."""
    non_space = [ch for ch in name if not ch.isspace()]
    if not non_space:
        return False
    digits = sum(ch.isdigit() for ch in non_space)
    return digits * 2 > len(non_space)


def cluster_entities(
    names: list[str],
    emb: np.ndarray,
    threshold: float = 0.8,
) -> list[int]:
    """Gộp thực thể bằng UPGMA (average linkage, metric cosine) rồi fcluster(t=1 - threshold).

    - Thực thể số (is_numeric_entity) luôn là cụm riêng, không đưa vào clustering.
    - Tên giống hệt sau normalize_claim luôn cùng cụm (kể cả thực thể số).
    - 0 hoặc 1 tên duy nhất (sau khi bỏ thực thể số): không gọi linkage.
    - Trả về mã cụm đánh số 0, 1, 2... theo lần xuất hiện đầu tiên.
    """
    n = len(names)
    if n == 0:
        return []
    unit = _unit_rows(emb, n)

    norm_names = [normalize_claim(name) for name in names]
    # Xét số trên tên đã chuẩn hóa để tên giống hệt sau chuẩn hóa luôn cùng cụm ("12a" và "12a.").
    numeric_flags = [is_numeric_entity(name) for name in norm_names]

    unique_non_num_norms: list[str] = []
    unique_non_num_embs: list[np.ndarray] = []
    seen_non_num: set[str] = set()

    for idx, (norm_name, is_num) in enumerate(zip(norm_names, numeric_flags)):
        if is_num:
            continue
        if norm_name not in seen_non_num:
            seen_non_num.add(norm_name)
            unique_non_num_norms.append(norm_name)
            unique_non_num_embs.append(unit[idx])

    non_num_cluster_of: dict[str, int] = {}
    if len(unique_non_num_norms) == 1:
        non_num_cluster_of[unique_non_num_norms[0]] = 1
    elif len(unique_non_num_norms) >= 2:
        mat = np.vstack(unique_non_num_embs)
        z = linkage(mat, method="average", metric="cosine")
        raw_labels = fcluster(z, t=1.0 - threshold, criterion="distance")
        for norm_name, label in zip(unique_non_num_norms, raw_labels):
            non_num_cluster_of[norm_name] = int(label)

    cluster_key_to_id: dict[tuple[str, int | str], int] = {}
    result: list[int] = []
    for norm_name, is_num in zip(norm_names, numeric_flags):
        if is_num:
            key: tuple[str, int | str] = ("num", norm_name)
        else:
            key = ("ent", non_num_cluster_of[norm_name])
        if key not in cluster_key_to_id:
            cluster_key_to_id[key] = len(cluster_key_to_id)
        result.append(cluster_key_to_id[key])
    return result


def build_graph(claims: list[dict], entity_cluster: dict[str, int]) -> dict:
    """Dựng đồ thị cục bộ {"nodes": [...], "edges": [...]} từ danh sách claim và ánh xạ cụm thực thể.

    - Mỗi claim là một cạnh vô hướng nối nút subject (u) và nút object (v); giữ vòng tự thân và đa cạnh.
    - Tên đại diện của nút: tên xuất hiện nhiều nhất trong cụm, hòa thì tên xuất hiện trước.
    """
    node_counts: dict[int, Counter[str]] = {}
    edges: list[dict] = []

    for claim in claims:
        subj = claim["subject"]
        obj = claim["object"]
        u = int(entity_cluster[subj])
        v = int(entity_cluster[obj])

        edges.append({"claim_id": claim["claim_id"], "u": u, "v": v})

        node_counts.setdefault(u, Counter())[subj] += 1
        node_counts.setdefault(v, Counter())[obj] += 1

    nodes: list[dict] = []
    for node_id in sorted(node_counts):
        counts = node_counts[node_id]
        # Counter giữ thứ tự chèn; max chọn số lần lớn nhất và giữ phần tử đầu tiên khi hòa.
        rep_name = max(counts.items(), key=lambda kv: kv[1])[0]
        members = list(counts.keys())
        nodes.append(
            {
                "node_id": node_id,
                "name": rep_name,
                "members": members,
                "numeric": is_numeric_entity(rep_name),
            }
        )

    return {"nodes": nodes, "edges": edges}


def claim_neighbors(graph: dict) -> dict[str, set[str]]:
    """Ánh xạ mỗi claim_id -> tập claim_id láng giềng 1-hop (có chung ít nhất một nút, không gồm chính nó)."""
    edges = graph.get("edges", [])
    node_to_claims: dict[int, list[str]] = {}
    for edge in edges:
        cid = edge["claim_id"]
        u, v = edge["u"], edge["v"]
        node_to_claims.setdefault(u, []).append(cid)
        if v != u:
            node_to_claims.setdefault(v, []).append(cid)

    neighbors: dict[str, set[str]] = {}
    for edge in edges:
        cid = edge["claim_id"]
        u, v = edge["u"], edge["v"]
        nbrs = set(node_to_claims.get(u, ())) | set(node_to_claims.get(v, ()))
        nbrs.discard(cid)
        neighbors[cid] = nbrs
    return neighbors


def top_claims(scores: dict[str, float], k: int = 10) -> list[str]:
    """Lấy k claim có điểm reranker cao nhất; hòa điểm thì theo claim_id tăng dần."""
    if k <= 0 or not scores:
        return []
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    return [cid for cid, _ in ranked[:k]]


def select_claims_of_interest(
    ranked: list[str],
    neighbors: dict[str, set[str]],
) -> list[str]:
    """Chọn claim of interest theo kiểu non-maximum suppression trên láng giềng 1-hop.

    Duyệt danh sách ứng viên đã xếp giảm dần theo điểm tóm tắt thử (bước S6);
    giữ một claim nếu nó KHÔNG là láng giềng 1-hop của bất kỳ claim nào đã giữ trước đó.
    """
    selected: list[str] = []
    selected_set: set[str] = set()
    blocked: set[str] = set()
    for cid in ranked:
        if cid in blocked or cid in selected_set:
            continue
        selected.append(cid)
        selected_set.add(cid)
        blocked.update(neighbors.get(cid, ()))
    return selected


def summary_plan(
    neighbors: dict[str, set[str]],
    start: str,
) -> list[list[tuple[str, list[str]]]]:
    """Lập kế hoạch tóm tắt theo tầng từ NGOÀI VÀO TRONG cho một claim of interest.

    - Tầng i = các claim cách start đúng i bước theo BFS trên claim_neighbors (trong thành phần liên thông của start).
    - Mỗi phần tử là (claim_id, con) với con = các láng giềng của claim_id ở tầng i + 1 (tầng ngoài cùng có con rỗng).
    - Phần tử cuối cùng là [(start, con_của_start)].
    - Thứ tự trong mỗi tầng và trong danh sách con đều theo claim_id tăng dần (tất định).
    """
    dist: dict[str, int] = {start: 0}
    queue: deque[str] = deque([start])

    while queue:
        cur = queue.popleft()
        cur_d = dist[cur]
        for nxt in sorted(neighbors.get(cur, ())):
            if nxt not in dist:
                dist[nxt] = cur_d + 1
                queue.append(nxt)

    max_depth = max(dist.values())
    by_depth: list[list[str]] = [[] for _ in range(max_depth + 1)]
    for cid, d in dist.items():
        by_depth[d].append(cid)
    for layer in by_depth:
        layer.sort()

    plan: list[list[tuple[str, list[str]]]] = []
    for d in range(max_depth, -1, -1):
        child_pool = set(by_depth[d + 1]) if d < max_depth else set()
        layer_items: list[tuple[str, list[str]]] = []
        for cid in by_depth[d]:
            children = sorted(neighbors.get(cid, set()) & child_pool)
            layer_items.append((cid, children))
        plan.append(layer_items)
    return plan


def plan_to_layers(plan: list[list[tuple[str, list[str]]]]) -> list[list[str]]:
    """Chuyển đầu ra summary_plan sang định dạng trường `layers` trong file đồ thị JSONL."""
    return [[cid for cid, _ in layer] for layer in plan]


def graph_record(
    *,
    question_idx: str,
    config: str,
    chunk_ids: list[str],
    claims: list[dict],
    nodes: list[dict],
    edges: list[dict],
    top_claims_ids: list[str],
    coi_scores: dict[str, float],
    claims_of_interest: list[str],
    layers: dict[str, list[list[str]]],
    summaries: dict[str, str],
    compressed: bool = False,
) -> dict:
    """Dựng bản ghi JSON chuẩn cho một dòng trong outputs/graphs/<cấu hình>_<split>.jsonl."""
    return {
        "question_idx": question_idx,
        "config": config,
        "chunk_ids": list(chunk_ids),
        "claims": list(claims),
        "nodes": list(nodes),
        "edges": list(edges),
        "top_claims": list(top_claims_ids),
        "coi_scores": dict(coi_scores),
        "claims_of_interest": list(claims_of_interest),
        "layers": {k: [list(layer) for layer in v] for k, v in layers.items()},
        "summaries": dict(summaries),
        "compressed": bool(compressed),
    }