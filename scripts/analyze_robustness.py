"""GĐ6 mục 7: các phép kiểm độ bền không cần GPU (docs/giai_doan_6/README.md).

    python -m scripts.analyze_robustness            # in bảng
    python -m scripts.analyze_robustness --nodes    # thêm phiếu 40 nút gộp mờ ngẫu nhiên cho người đếm tỉ lệ gộp sai

1. Multi-hop eval theo loại chỉ dẫn của câu hỏi: regex, thay bằng nhãn người (H1) khi đã có phiếu chấm.
2. Tỉ lệ claim nằm trong cây; số câu có claim đáp án ngoài cây.
3. L7 (claim đáp án có trong top-10 nhưng bị loại khỏi gốc) khi bỏ hẳn gộp thực thể mờ.
"""

from __future__ import annotations

import argparse
import json
import random
import re
from pathlib import Path

from scripts.analyze_depth import labels, locate, rate
from scripts.analyze_human_check import read_xlsx
from scripts.analyze_loss import answer_tokens
from scripts.analyze_multihop import compare
from scripts.analyze_multihop import labels as judge
from scripts.sheets import write_sheet
from src.claims.graph import build_graph, claim_neighbors, normalize_claim, select_claims_of_interest
from src.data import load_multihop, read_jsonl

HC = Path("outputs/human_check")
H1 = HC / "da_cham" / "h1.xlsx"
KINDS = {"VI_TRI": "vị trí trong danh sách", "LOAI_TRU": "một mục khác trong danh sách", "NOI_DUNG": "còn lại"}
# Chỉ xét vế đầu câu hỏi (trước dấu ;), là vế chỉ ra thực thể ẩn
_POSITION = re.compile(r"ngay trước|ngay sau|nêu cuối|cuối cùng|đầu tiên|trước tiên|nêu giữa|\bgiữa\b.*\blà một|nêu sau|, sau hội chứng")
_OTHER = re.compile(r"\bkhác\b")

NODE_GUIDE = """GĐ6: đếm tỉ lệ gộp thực thể sai

NGƯỜI CHẤM (tên):

Mỗi dòng là một nút của đồ thị: máy đã coi các tên cách nhau bằng dấu | là cùng một thực thể.
Tự đọc và tự quyết định. Không dùng ChatGPT, Gemini, Claude hay script.

Cột gop_dung:
DUNG: mọi tên chỉ cùng một thứ (từ đồng nghĩa, viết tắt, thêm bớt từ không đổi nghĩa).
SAI: có ít nhất hai tên chỉ hai thứ khác nhau, kể cả khi chỉ khác liều lượng, bộ phận, loại hay phạm vi (vd "trạch tả 8g" với "táo nhân 8g"; "ung thư vú" với "điều trị ung thư vú").
KHONG_RO: không đủ thông tin để quyết định.
Cột ghi_chu: tùy chọn. Không sửa cột khác.
"""


def cue(question: str) -> str:
    """Loại chỉ dẫn tới thực thể ẩn, theo regex."""
    first = question.split(";")[0]
    return "VI_TRI" if _POSITION.search(first) else "LOAI_TRU" if _OTHER.search(first) else "NOI_DUNG"


def tree_share(graph: dict) -> tuple[int, int]:
    """(số claim nằm trong ít nhất một cây, tổng số claim)."""
    tree = {c for layers in graph["layers"].values() for layer in layers for c in layer}
    return len(tree), len(graph["claims"])


def roots_without_fuzzy_merge(graph: dict) -> list[str]:
    """Chọn lại gốc với cùng điểm tóm tắt thử, nhưng hai thực thể chỉ chung nút khi trùng tên sau chuẩn hóa."""
    ids: dict[str, int] = {}
    cluster = {n: ids.setdefault(normalize_claim(n), len(ids)) for c in graph["claims"] for n in (c["subject"], c["object"])}
    score = graph["coi_scores"]
    ranked = sorted(score, key=lambda c: (-score[c], int(c[1:])))
    return select_claims_of_interest(ranked, claim_neighbors(build_graph(graph["claims"], cluster)))


def cues() -> None:
    ev = set(json.loads(Path("docs/giai_doan_3/multihop_split.json").read_text(encoding="utf-8"))["eval"])
    kind = {q["question_idx"]: cue(q["question"]) for q in load_multihop("data") if q["question_idx"] in ev}
    source = "regex"
    if H1.exists():
        ids = json.loads((HC / "h1_key.json").read_text(encoding="utf-8"))
        kind, source = {ids[r["id"]]: r["loai_chi_dan"] for r in read_xlsx(H1)}, "người chấm H1"
    raw, summ = judge("B2g"), judge("Fullg")
    print(f"1. Multi-hop eval, tỉ lệ ĐÚNG B2g -> Fullg theo loại chỉ dẫn ({source}); p McNemar, chưa hiệu chỉnh")
    for k, name in KINDS.items():
        qs = [q for q in kind if kind[q] == k]
        r = compare(raw, summ, qs)
        print(f"  {name:30} n {len(qs):>3}  {rate(raw[q] == 'DUNG' for q in qs):.3f} -> "
              f"{rate(summ[q] == 'DUNG' for q in qs):.3f}  p {r['p']:.4f}")


def trees() -> None:
    print("\n2. Claim trong cây, và vị trí claim đáp án ở câu mà đoạn thô đủ")
    for name, answers, suff in (("Full_test", "B2_test", "B2_test"), ("Fullg_multihop", "B2g_multihop", "B2g_multihop_eval")):
        graphs = {g["question_idx"]: g for g in read_jsonl(f"outputs/graphs/{name}.jsonl")}
        ok = labels("sufficiency", suff, "DU")
        shares = [tree_share(graphs[q]) for q in ok]
        inside, total = map(sum, zip(*shares))
        rows = {r["question_idx"]: r for r in read_jsonl(f"outputs/{answers}.jsonl")}
        tokens = {q: answer_tokens(rows[q]["reference"], rows[q]["question"]) for q in ok if ok[q]}
        place = [locate(graphs[q], t)[0] for q, t in tokens.items() if t]
        print(f"  {name:15} claim trong cây {inside}/{total} = {inside / total:.3f} (trung bình theo câu {rate(a / b for a, b in shares):.3f}); "
              f"claim đáp án ngoài cây {place.count('ngoài cây')}/{len(place)}")


def blocked_roots() -> None:
    graphs = {g["question_idx"]: g for g in read_jsonl("outputs/graphs/Full_test.jsonl")}
    ok, n, still = labels("sufficiency", "B2_test", "DU"), 0, 0
    for r in read_jsonl("outputs/B2_test.jsonl"):
        q, tokens = r["question_idx"], answer_tokens(r["reference"], r["question"])
        if not ok[q] or not tokens:
            continue
        place, best, *_ = locate(graphs[q], tokens)
        if place == "tầng 1" and best in graphs[q]["top_claims"]:
            n += 1
            still += best not in roots_without_fuzzy_merge(graphs[q])
    print(f"\n3. Claim đáp án trong top-10 nhưng bị loại khỏi gốc: {n} câu; bỏ hẳn gộp mờ vẫn bị loại: {still}/{n}")


def node_sheet(n: int = 40) -> None:
    """Phiếu đếm tỉ lệ gộp sai: nút có ít nhất hai tên khác nhau sau chuẩn hóa, lấy đều trên mọi nút của test."""
    nodes = [x["members"] for g in read_jsonl("outputs/graphs/Full_test.jsonl") for x in g["nodes"]
             if len({normalize_claim(m) for m in x["members"]}) > 1]
    sample = random.Random(42).sample(nodes, n)
    rows = [{"id": f"e{i:02d}", "cac_ten_bi_gop": " | ".join(m)} for i, m in enumerate(sample, 1)]
    path = HC / "gop_thuc_the.xlsx"
    write_sheet(path, ["id", "cac_ten_bi_gop", "gop_dung", "ghi_chu"], rows, {"gop_dung": ["DUNG", "SAI", "KHONG_RO"]},
                NODE_GUIDE, {"id": 7, "cac_ten_bi_gop": 100, "ghi_chu": 40})
    print(f"\nPhiếu {path}: {n} nút trong {len(nodes)} nút gộp từ hai tên trở lên")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--nodes", action="store_true")
    args = p.parse_args()
    cues()
    trees()
    blocked_roots()
    if args.nodes:
        node_sheet()


if __name__ == "__main__":
    main()
