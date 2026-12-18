"""Ví dụ định tính cho báo cáo (GĐ3 T9, GĐ4 R4 và Q6): chọn theo luật cố định, không chọn tay.

    python -m scripts.vi_du_dinh_tinh

Năm nhóm. Mỗi nhóm in số câu thỏa điều kiện và chi tiết một câu lấy ngẫu nhiên (seed 42) trong nhóm, trừ nhóm 2
dùng mhf_009 (đã chỉ định từ GĐ3, mục 1.4, trước khi có luật này):
1. Mất ở tóm tắt (test 400): B2 ĐÚNG, Full SAI, độ phủ đáp án của ngữ cảnh B2 >= 0,8 và của tóm tắt Full < 0,5.
2. Có đủ hai bài vẫn mất (multi-hop 180): B2g ĐÚNG, Fullg SAI (GĐ4 Q13). mhf_009 dùng để dò claim qua các tầng;
   thêm một câu chọn ngẫu nhiên để đối chiếu câu trả lời (nhãn B2g của mhf_009 là lỗi judge, xem docs/giai_doan_3/vi_du.md).
3. Bước nhảy sửa đúng (multi-hop eval 120): B2-gd3 SAI, Ours ĐÚNG, đoạn ẩn nằm trong 3 đoạn hop.
4. Bước nhảy kéo sai (test 400): B2-gd3 ĐÚNG, Ours SAI.
5. Chỉ đoạn gốc tìm ra cầu nối (multi-hop dev 60): bài ẩn trong 10 ứng viên đầu của P-hop nhưng không của claim (GĐ4 Q6).
"""

from __future__ import annotations

import json
import random
import zipfile
from pathlib import Path

from scripts.analyze_hop_eval import link_rankings
from scripts.analyze_loss import answer_tokens, coverage, stage_texts
from src.data import load_multihop, read_jsonl
from src.retrieval import tokenize

OUT = Path("outputs")
SEED = 42
FIXED_FULLG = "mhf_009"


def load(config: str, split: str) -> tuple[dict[str, dict], dict[str, dict]]:
    """(câu trả lời, nhãn judge) theo question_idx."""
    ans = {r["question_idx"]: r for r in read_jsonl(OUT / f"{config}_{split}.jsonl")}
    lab = {r["question_idx"]: r for r in read_jsonl(OUT / "judge" / f"{config}_{split}.jsonl")}
    return ans, lab


def ok(lab: dict[str, dict], q: str) -> bool:
    return lab[q]["label"] == "DUNG"


def wrong(lab: dict[str, dict], q: str) -> bool:
    return lab[q]["label"] == "SAI"


def pick(cands: list[str], rng: random.Random) -> str:
    return rng.choice(sorted(cands))


def show(title: str, cands: list[str], chosen: str) -> None:
    print(f"\n{'=' * 100}\n{title}\n{len(cands)} câu thỏa điều kiện; chọn {chosen}")


def answer_line(name: str, ans: dict, lab: dict) -> None:
    extra = f" thuc_the={lab['thuc_the']} noi_dung={lab['noi_dung']}" if "thuc_the" in lab else ""
    print(f"- {name} [{lab['label']}{extra}] judge: {lab['ly_do']}\n  {ans['prediction']}")


def depth_of(graph: dict, coi: str, claim_id: str) -> int | None:
    """Tầng của claim trong cây quanh claim of interest (0 = gốc); None nếu không có trong cây."""
    for d, layer in enumerate(reversed(graph["layers"][coi])):
        if claim_id in layer:
            return d
    return None


def main() -> None:
    rng = random.Random(SEED)
    chunks_text = {c["chunk_id"]: c for c in read_jsonl(Path("data") / "chunks.jsonl")}
    q_mh = {q["question_idx"]: q for q in load_multihop("data")}
    split = json.load(open("docs/giai_doan_3/multihop_split.json", encoding="utf-8"))

    # 1. Mất ở tóm tắt, test 400
    b2, b2l = load("B2", "test")
    full, fulll = load("Full", "test")
    tok = {q: answer_tokens(b2[q]["reference"], b2[q]["question"]) for q in b2}
    cands = [q for q in b2 if ok(b2l, q) and wrong(fulll, q)
             and coverage(tok[q], b2[q]["context"]) >= 0.8 and coverage(tok[q], full[q]["context"]) < 0.5]
    q = pick(cands, rng)
    show("1. Mất ở tóm tắt (test): B2 ĐÚNG, Full SAI, độ phủ B2 >= 0,8, Full < 0,5", cands, q)
    print(f"Câu hỏi: {b2[q]['question']}\nĐáp án mẫu: {b2[q]['reference']}")
    answer_line("B2", b2[q], b2l[q])
    answer_line("Full", full[q], fulll[q])
    graph = next(g for g in read_jsonl(OUT / "graphs" / "Full_test.jsonl") if g["question_idx"] == q)
    st = stage_texts(graph, {c: chunks_text[c]["text"] for c in graph["chunk_ids"]})
    print("Độ phủ đáp án theo bước: " + ", ".join(f"{k} {coverage(tok[q], v):.2f}" for k, v in st.items()))
    print(f"Ngữ cảnh Full (tóm tắt) đưa vào LLM:\n  {full[q]['context']}")

    # 2. Có đủ hai bài vẫn mất, multi-hop 180
    b2g, b2gl = load("B2g", "multihop")
    fg, fgl = load("Fullg", "multihop")
    cands = [q for q in b2g if ok(b2gl, q) and wrong(fgl, q)]
    q = FIXED_FULLG
    assert q in cands, f"{q} không còn thỏa điều kiện nhóm 2"
    show("2. Có đủ đoạn của hai bài vẫn mất (multi-hop 180): B2g ĐÚNG, Fullg SAI; câu cố định từ GĐ3", cands, q)
    hid = q_mh[q]["hidden_entity"]
    print(f"Câu hỏi: {fg[q]['question']}\nĐáp án mẫu: {fg[q]['reference']}\nThực thể ẩn: {hid}")
    answer_line("B2g", b2g[q], b2gl[q])
    answer_line("Fullg", fg[q], fgl[q])
    graph = next(g for g in read_jsonl(OUT / "graphs" / "Fullg_multihop.jsonl") if g["question_idx"] == q)
    key = " ".join(tokenize(hid))
    hits = [c for c in graph["claims"] if key in " ".join(tokenize(c["text"]))]
    print(f"Claim nhắc '{hid}': {len(hits)}; trong top-10 claim: "
          f"{sum(c['claim_id'] in graph['top_claims'] for c in hits)}; là claim of interest: "
          f"{sum(c['claim_id'] in graph['claims_of_interest'] for c in hits)}")
    for c in hits:
        print(f"  {c['claim_id']}: {c['text']}")
    for coi in graph["claims_of_interest"]:
        depths = {c["claim_id"]: depth_of(graph, coi, c["claim_id"]) for c in hits}
        root = next(c["text"] for c in graph["claims"] if c["claim_id"] == coi)
        print(f"Cây quanh {coi} (gốc: {root})\n  tầng của các claim trên: {depths}; "
              f"tóm tắt có '{hid}': {key in ' '.join(tokenize(graph['summaries'][coi]))}")

    q2 = pick([x for x in cands if x != FIXED_FULLG], rng)
    print(f"\nCâu đối chiếu B2g/Fullg chọn ngẫu nhiên trong nhóm (trừ {FIXED_FULLG}): {q2}")
    print(f"Câu hỏi: {fg[q2]['question']}\nĐáp án mẫu: {fg[q2]['reference']}\nThực thể ẩn: {q_mh[q2]['hidden_entity']}")
    answer_line("B2g", b2g[q2], b2gl[q2])
    answer_line("Fullg", fg[q2], fgl[q2])

    # 3. Bước nhảy sửa đúng, multi-hop eval 120
    hop = {r["question_idx"]: r for r in read_jsonl(OUT / "hop" / "hop_multihop.jsonl")}
    bg, bgl = load("B2-gd3", "multihop_eval")
    ours, oursl = load("B2+hop-m10n3", "multihop_eval")
    cands = [q for q in split["eval"] if wrong(bgl, q) and ok(oursl, q)
             and q_mh[q]["hidden_chunk_id"] in ours[q]["chunk_ids"][5:]]
    q = pick(cands, rng)
    show("3. Bước nhảy sửa đúng (multi-hop eval): B2-gd3 SAI, Ours ĐÚNG, đoạn ẩn trong 3 đoạn hop", cands, q)
    print(f"Câu hỏi: {ours[q]['question']}\nĐáp án mẫu: {ours[q]['reference']}\nThực thể ẩn: {q_mh[q]['hidden_entity']} "
          f"(bài {q_mh[q]['hidden_doc_id']})")
    answer_line("B2-gd3", bg[q], bgl[q])
    answer_line("Ours", ours[q], oursl[q])
    d = next(d for d in hop[q]["docs"] if d["doc_id"] == q_mh[q]["hidden_doc_id"])
    rank = [x["doc_id"] for x in hop[q]["docs"]].index(d["doc_id"]) + 1
    print(f"Bài ẩn đứng hạng {rank} trong ứng viên, {d['n_claims']} claim nhắc tới; claim cầu nối: {d['bridge']}")
    print(f"Đoạn hop thêm vào: {ours[q]['chunk_ids'][5:]}")

    # 4. Bước nhảy kéo sai, test 400
    bg, bgl = load("B2-gd3", "test")
    ours, oursl = load("B2+hop-m10n3", "test")
    cands = [q for q in bg if ok(bgl, q) and wrong(oursl, q)]
    q = pick(cands, rng)
    show("4. Bước nhảy kéo sai (test): B2-gd3 ĐÚNG, Ours SAI", cands, q)
    print(f"Câu hỏi: {ours[q]['question']}\nĐáp án mẫu: {ours[q]['reference']}")
    answer_line("B2-gd3", bg[q], bgl[q])
    answer_line("Ours", ours[q], oursl[q])
    assert ours[q]["chunk_ids"][:5] == bg[q]["chunk_ids"], "Ours phải giữ nguyên 5 đoạn B2"
    for c in ours[q]["chunk_ids"][5:]:
        print(f"  đoạn hop {c}: {chunks_text[c]['heading']} / {chunks_text[c]['section_title']}")

    # 5. Chỉ đoạn gốc tìm ra cầu nối, multi-hop dev 60
    ranked = link_rankings(split["dev"], q_mh, hop)
    cands = [q for q in split["dev"] if q_mh[q]["hidden_doc_id"] in ranked[q]["đoạn gốc"][:10]
             and q_mh[q]["hidden_doc_id"] not in ranked[q]["claim"][:10]]
    q = pick(cands, rng)
    show("5. Chỉ đoạn gốc tìm ra cầu nối (multi-hop dev): bài ẩn trong top-10 P-hop, không trong top-10 claim", cands, q)
    hid, hdoc = q_mh[q]["hidden_entity"], q_mh[q]["hidden_doc_id"]
    kw = next(c["keyword"] for c in chunks_text.values() if c["doc_id"] == hdoc)
    print(f"Câu hỏi: {q_mh[q]['question']}\nThực thể ẩn: {hid}; keyword bài ẩn: {kw} ({hdoc})")
    print(f"Hạng bài ẩn: đoạn gốc {ranked[q]['đoạn gốc'].index(hdoc) + 1}, claim "
          f"{ranked[q]['claim'].index(hdoc) + 1 if hdoc in ranked[q]['claim'] else 'không có'}")
    norm_kw = " ".join(tokenize(kw))
    b2r = {r["question_idx"]: r for r in read_jsonl(Path("data") / "retrieved_multihop.jsonl")}[q]
    for c in b2r["chunk_ids"]:
        text = " ".join(tokenize(chunks_text[c]["text"]))
        if norm_kw in text:
            i = text.index(norm_kw)
            print(f"  đoạn B2 {c} có keyword: ...{text[max(0, i - 150):i + 150]}...")
    z = zipfile.ZipFile(OUT / "kaggle05_v2_full" / "claims_outputs.zip")
    claims = next(r for r in map(json.loads, z.open("claims/question_claims_T_multihop_k5.jsonl"))
                  if r["question_idx"] == q)["claims"]
    with_kw = [c["text"] for c in claims if f" {norm_kw} " in f" {' '.join(tokenize(c['text']))} "]
    print(f"Claim (S1, {len(claims)} claim) chứa keyword trọn cụm: {len(with_kw)}")
    for t in with_kw:
        print(f"  {t}")


if __name__ == "__main__":
    main()
