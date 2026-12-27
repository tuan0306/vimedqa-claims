import pytest

from src.claims.pipeline import (
    _drop_cut_claim,
    extract_claims,
    extract_triples,
    keyword_rate,
    question_claims,
)
from src.llm import LLM
from src.prompts import CLAIM_MAX_TOKENS


def _chunk(cid: str, keyword: str = "Acecyst") -> dict:
    heading, section = f"{keyword} là thuốc gì?", "Tác dụng phụ"
    return {"chunk_id": cid, "heading": heading, "keyword": keyword, "section_title": section,
            "text": f"{heading}\n{section}\n\nThuốc {keyword} có thể gây đau đầu, buồn ngủ. ({cid})"}


class ScriptedBackend:
    """Backend giả: chọn câu trả lời theo nội dung prompt; ghi lại số hội thoại mỗi lần gọi để kiểm tra việc gom lô."""

    def __init__(self, rules, n_out=50):
        self.rules, self.n_out, self.calls = rules, n_out, []

    def __call__(self, convs, max_tokens, temperature):
        self.calls.append(len(convs))
        out = []
        for c in convs:
            prompt = c[-1]["content"]
            text = next(ans(prompt) for test, ans in self.rules if test(prompt))
            n_out = self.n_out(prompt, max_tokens) if callable(self.n_out) else self.n_out
            out.append((text, 100, n_out))
        return out


def _is_p1(p):
    return p.startswith("Hãy trích xuất TOÀN BỘ")


def _is_p2(p):
    return p.startswith("Bạn được cung cấp một đoạn văn")


def test_extract_claims_batches_both_variants_and_merges_gleaning(tmp_path):
    rules = [
        (_is_p1, lambda p: "CLAIM: Thuốc Acecyst có thể gây đau đầu.\nCLAIM: Thuốc Acecyst có thể gây buồn ngủ."),
        (_is_p2, lambda p: "CLAIM: Thuốc Acecyst có thể gây buồn ngủ.\nCLAIM: Thuốc Acecyst gây khô miệng."),
    ]
    fake = ScriptedBackend(rules)
    llm = LLM(cache_path=tmp_path / "c.sqlite", backend=fake)
    res = extract_claims(llm, [_chunk("a"), _chunk("b")], ("T", "noT"))
    assert fake.calls == [4, 4]  # mỗi bước một lần gọi cho cả 2 đoạn × 2 bản prompt
    rec = res["T"]["a"]
    assert rec["claims"] == ["Thuốc Acecyst có thể gây đau đầu.", "Thuốc Acecyst có thể gây buồn ngủ.",
                             "Thuốc Acecyst gây khô miệng."]  # claim trùng của lượt bổ sung bị bỏ
    assert rec["n_p1"] == 2 and not rec["truncated_p1"] and not rec["truncated_p2"]
    assert set(res) == {"T", "noT"} and set(res["noT"]) == {"a", "b"}
    # chạy lại: đọc hết từ cache
    extract_claims(llm, [_chunk("a"), _chunk("b")], ("T", "noT"))
    assert fake.calls == [4, 4]


def test_extract_claims_glean_sees_first_pass_claims(tmp_path):
    seen = []

    def glean(p):
        seen.append(p)
        return "NO_ADDITIONAL_CLAIMS"

    llm = LLM(cache_path=tmp_path / "c.sqlite",
              backend=ScriptedBackend([(_is_p1, lambda p: "CLAIM: Thuốc Acecyst gây ho."), (_is_p2, glean)]))
    res = extract_claims(llm, [_chunk("a")], ("T",))
    assert "CLAIM: Thuốc Acecyst gây ho." in seen[0]
    assert res["T"]["a"]["claims"] == ["Thuốc Acecyst gây ho."]


def test_drop_cut_claim_only_when_truncated_mid_sentence():
    out = "CLAIM: Thuốc A gây ho.\nCLAIM: Thuốc A gây chóng mặt khi dùng chung với"
    claims = ["Thuốc A gây ho.", "Thuốc A gây chóng mặt khi dùng chung với"]
    assert _drop_cut_claim(claims, out, 768, 768) == (["Thuốc A gây ho."], True)
    assert _drop_cut_claim(claims, out, 100, 768) == (claims, False)  # không chạm max_tokens: giữ
    assert _drop_cut_claim(claims, out, None, 768) == (claims, False)
    full = ["Thuốc A gây ho.", "Thuốc A gây sốt."]
    assert _drop_cut_claim(full, "CLAIM: Thuốc A gây ho.\nCLAIM: Thuốc A gây sốt.", 768, 768) == (full, True)
    # claim cuối không nằm ở cuối output (sau nó là dòng rác bị cắt): giữ
    assert _drop_cut_claim(claims[:1], "CLAIM: Thuốc A gây ho.\nGhi chú: thông tin chỉ", 768, 768) == (claims[:1], True)


def test_extract_claims_truncated_first_pass_drops_cut_claim(tmp_path):
    rules = [(_is_p1, lambda p: "CLAIM: Thuốc Acecyst gây ho.\nCLAIM: Thuốc Acecyst gây chóng mặt khi"),
             (_is_p2, lambda p: "NO_ADDITIONAL_CLAIMS")]
    n_out = lambda p, mt: mt if _is_p1(p) else 5  # noqa: E731
    llm = LLM(cache_path=tmp_path / "c.sqlite", backend=ScriptedBackend(rules, n_out=n_out))
    rec = extract_claims(llm, [_chunk("a")], ("T",))["T"]["a"]
    assert rec["claims"] == ["Thuốc Acecyst gây ho."] and rec["truncated_p1"] and not rec["truncated_p2"]
    assert CLAIM_MAX_TOKENS == 768


def test_extract_triples_fallback_chain(tmp_path):
    def p6(p):
        if "gây ho" in p:
            return "SUBJECT: thuốc A\nPREDICATE: gây\nOBJECT: ho"
        return "Không rõ."

    def fix(p):
        return "SUBJECT: thuốc B\nPREDICATE: trị\nOBJECT: sốt" if "trị sốt" in p else "vẫn lỗi"

    def ent(p):
        if "giảm đau" in p or "phát ban" in p:
            return "ENTITY_1: thuốc C\nENTITY_2: đau"
        return "không biết"

    def rel(p):
        return "PREDICATE: làm giảm" if "giảm đau" in p else "không rõ"

    rules = [
        (lambda p: p.startswith("Hãy trích xuất đúng MỘT bộ ba"), p6),
        (lambda p: p.startswith("Đầu ra trích xuất RDF triple"), fix),
        (lambda p: p.startswith("Hãy trích xuất đúng 2 thực thể"), ent),
        (lambda p: p.startswith("Dựa trên mệnh đề"), rel),
    ]
    fake = ScriptedBackend(rules)
    llm = LLM(cache_path=tmp_path / "c.sqlite", backend=fake)
    claims = ["Thuốc A gây ho.", "Thuốc B trị sốt.", "Thuốc C giảm đau.", "Thuốc D phát ban.", "Thuốc E lạ.",
              "Thuốc A gây ho."]
    kw = {c: "Thuốc X" for c in claims}
    res = extract_triples(llm, claims, kw)
    assert list(res) == claims[:5]  # trùng chỉ một lần, giữ thứ tự
    assert res["Thuốc A gây ho."] == {"claim": "Thuốc A gây ho.", "subject": "thuốc A", "predicate": "gây",
                                          "object": "ho", "source": "p6"}
    assert res["Thuốc B trị sốt."]["source"] == "6a"
    assert (res["Thuốc C giảm đau."]["subject"], res["Thuốc C giảm đau."]["predicate"],
            res["Thuốc C giảm đau."]["source"]) == ("thuốc C", "làm giảm", "6b")
    assert res["Thuốc D phát ban."]["source"] == "rule"  # có thực thể nhưng không có quan hệ
    assert (res["Thuốc E lạ."]["subject"], res["Thuốc E lạ."]["predicate"], res["Thuốc E lạ."]["source"]) == (
        "Thuốc X", "liên quan đến", "rule")
    # mỗi bước một lần gọi: P6 cho 5 claim, 6A cho 4, 6B-1 cho 3, 6B-2 cho 2 (có thực thể)
    assert fake.calls == [5, 4, 3, 2]


def test_extract_triples_all_parsed_makes_no_fallback_calls(tmp_path):
    fake = ScriptedBackend([(lambda p: True, lambda p: "SUBJECT: a\nPREDICATE: b\nOBJECT: c")])
    res = extract_triples(LLM(cache_path=tmp_path / "c.sqlite", backend=fake), ["x", "y"], {})
    assert fake.calls == [2] and {r["source"] for r in res.values()} == {"p6"}


def test_question_claims_order_and_keyword_rate():
    claims_of = {"a": {"claims": ["a1", "a2"]}, "b": {"claims": ["b1"]}}
    assert question_claims(["b", "a"], claims_of) == [
        {"text": "b1", "chunk_id": "b"}, {"text": "a1", "chunk_id": "a"}, {"text": "a2", "chunk_id": "a"}]
    assert keyword_rate(["Thuốc ACECYST gây ho.", "Gây sốt."], "Acecyst") == pytest.approx(0.5)
    assert keyword_rate([], "Acecyst") is None


# --- S4–S9 ---------------------------------------------------------------------------------------------------------

import numpy as np

from src.claims import pipeline as P
from src.claims.graph import GRAPH_RECORD_FIELDS

# Câu hỏi giả: c0 "A gây B" lặp ở hai đoạn (gộp trùng), c1 nối với c0 qua nút "bệnh B", c2 ở thành phần riêng.
ROW = {
    "question_idx": "q1", "question": "Thuốc A gây bệnh gì?", "chunk_ids": ["k0", "k1"],
    "claims": [
        {"text": "Thuốc A gây bệnh B.", "chunk_id": "k0", "score": 0.9},
        {"text": "Bệnh B do chất C.", "chunk_id": "k0", "score": 0.5},
        {"text": "Thuốc A gây bệnh B.", "chunk_id": "k1", "score": 0.9},
        {"text": "Thuốc D trị bệnh E.", "chunk_id": "k1", "score": 0.7},
    ],
}
TRIPLES = {
    "Thuốc A gây bệnh B.": ("thuốc A", "gây", "bệnh B"),
    "Bệnh B do chất C.": ("bệnh B", "do", "chất C"),
    "Thuốc D trị bệnh E.": ("thuốc D", "trị", "bệnh E"),
}
TRIPLE_OF = {c: {"claim": c, "subject": s, "predicate": p, "object": o, "source": "p6"}
             for c, (s, p, o) in TRIPLES.items()}


def _onehot(texts, vocab):
    """Mỗi văn bản khác nhau một vector trực giao: chỉ tên/văn bản giống hệt mới gộp."""
    return np.array([np.eye(len(vocab))[vocab.index(t)] for t in texts])


CLAIM_VOCAB = list(TRIPLES)
ENT_VOCAB = list(dict.fromkeys(e for s, _, o in TRIPLES.values() for e in (s, o)))


def _graph():
    return P.build_question_graph(ROW, TRIPLE_OF, lambda t: _onehot(t, CLAIM_VOCAB), lambda t: _onehot(t, ENT_VOCAB))


def _is(prefix):
    return lambda p: p.startswith(prefix)


S49_RULES = [
    (_is("Hãy viết một đoạn phân tích"), lambda p: "thử " + p.split("Mệnh đề chính: ")[1].split("\n")[0]),
    (_is("Bạn được giao nhiệm vụ làm giàu ngữ cảnh và tổng hợp các mệnh đề"),
     lambda p: "tầng " + p.rsplit("Các mệnh đề hiện tại cần được làm giàu ngữ cảnh:\n", 1)[1].split("\n")[0]),
    (_is("Bạn được giao nhiệm vụ làm giàu ngữ cảnh và tổng hợp mệnh đề y khoa chính"), lambda p: "phẳng"),
    (_is("Dựa vào các tài liệu"), lambda p: "đáp"),
]


def _rerank_trials(pairs):
    # tóm tắt thử của c2 điểm cao nhất, rồi c0, rồi c1 (c1 là láng giềng của c0 nên bị loại)
    order = {"thử Thuốc D trị bệnh E.": 0.9, "thử Thuốc A gây bệnh B.": 0.8, "thử Bệnh B do chất C.": 0.7}
    return [order.get(t, 0.0) for _, t in pairs]


def test_build_question_graph_merges_duplicates_and_links_shared_entities():
    s = _graph()
    assert [c["claim_id"] for c in s["claims"]] == ["c0", "c1", "c2"]
    c0 = s["by_id"]["c0"]
    assert c0["sources"] == ["k0", "k1"] and c0["subject"] == "thuốc A" and c0["triple_source"] == "p6"
    assert set(s["claims"][0]) == {"claim_id", "text", "sources", "subject", "predicate", "object", "triple_source",
                                    "score"}
    assert s["n_raw_claims"] == 4
    assert s["neighbors"] == {"c0": {"c1"}, "c1": {"c0"}, "c2": set()}
    assert s["top_claims"] == ["c0", "c2", "c1"]


def test_s5_to_s9_batches_and_builds_every_context(tmp_path):
    backend = ScriptedBackend(S49_RULES)
    llm = LLM(cache_path=tmp_path / "c.sqlite", backend=backend)
    s = _graph()
    P.trial_summaries(llm, [s])
    assert backend.calls == [3]  # một lần gọi cho cả top-10
    assert s["trials"]["c2"] == "thử Thuốc D trị bệnh E."

    P.choose_claims_of_interest([s], _rerank_trials)
    assert s["coi_scores"] == {"c0": 0.8, "c1": 0.7, "c2": 0.9}
    assert s["claims_of_interest"] == ["c2", "c0"]  # c1 là láng giềng của c0 đã giữ
    assert s["plans"]["c0"] == [[("c1", [])], [("c0", ["c1"])]]

    P.layer_summaries(llm, [s], n_tokens=len, embed=None, rerank=None)
    assert backend.calls[1:] == [1]  # chỉ c0 có con; c2 và c1 không gọi LLM
    assert s["summaries"] == {"c2": "Thuốc D trị bệnh E.", "c0": "tầng Thuốc A gây bệnh B."}
    assert s["compressed"] is False

    P.flat_summaries(llm, [s])
    assert s["flat_summaries"] == {"c2": "Thuốc D trị bệnh E.", "c0": "phẳng"}

    top1 = "Tiêu đề\nMục\n\nĐoạn top-1."
    ctx = {c: P.build_context(s, c, top1) for c in P.CONFIGS}
    assert ctx["A1"] == "[1] Thuốc A gây bệnh B.\n\n[2] Thuốc D trị bệnh E.\n\n[3] Bệnh B do chất C."
    assert ctx["Full"] == "[1] Thuốc D trị bệnh E.\n\n[2] tầng Thuốc A gây bệnh B."
    assert ctx["A2"] == "[1] Thuốc D trị bệnh E.\n\n[2] phẳng"
    assert ctx["H"] == ctx["Full"] + "\n\n[3] " + top1
    assert P.answer(llm, [s["question"]] * 4, list(ctx.values())) == ["đáp"] * 4

    rec = P.question_record(s, "Full", "Full-10")
    assert set(GRAPH_RECORD_FIELDS) <= set(rec) and rec["config"] == "Full-10"
    assert rec["layers"] == {"c2": [["c2"]], "c0": [["c1"], ["c0"]]}
    assert P.question_record(s, "A2", "A2")["summaries"]["c0"] == "phẳng"
    shape = P.graph_shape(s)
    assert shape["claims"] == 3 and shape["raw_claims"] == 4 and shape["max_node_degree"] == 2
    assert shape["depth"] == [0, 1] and shape["layer1"] == [0, 1] and shape["component"] == [1, 2]


def test_layer_summaries_runs_depths_in_order_across_questions(tmp_path):
    # Đường thẳng c0–c1–c2 (claim of interest c0): tầng c2 → c1 → c0, mỗi độ sâu một lần gọi
    backend = ScriptedBackend(S49_RULES)
    llm = LLM(cache_path=tmp_path / "c.sqlite", backend=backend)
    s = {"question": "?", "by_id": {f"c{i}": {"text": f"m{i}"} for i in range(3)},
         "claims_of_interest": ["c0"], "plans": {"c0": [[("c2", [])], [("c1", ["c2"])], [("c0", ["c1"])]]}}
    P.layer_summaries(llm, [s], n_tokens=len, embed=None, rerank=None)
    assert backend.calls == [1, 1]
    assert s["summaries"]["c0"] == "tầng m0"


def test_compress_children_kmeans_then_drop_lowest(tmp_path):
    # 6 tóm tắt con 500 ký tự (n_tokens = số ký tự) > 2.000: k = 2 cụm theo vector, mỗi cụm tóm tắt một lần
    kids = [f"{i}" * 500 for i in range(6)]
    vec = {k: ([1.0, 0.0] if i < 3 else [0.0, 1.0]) for i, k in enumerate(kids)}
    prompts = []

    def short(p):
        prompts.append(p)
        return "gộp"

    llm = LLM(cache_path=tmp_path / "c.sqlite", backend=ScriptedBackend([(lambda p: True, short)]))
    small = ["ngắn"]
    out, flags = P.compress_children(llm, [("?", "claim X", kids), ("?", "claim Y", small)], len,
                                     lambda t: np.array([vec[x] for x in t]), rerank=None)
    assert out == [["gộp", "gộp"], ["ngắn"]] and flags == [True, False]
    assert len(prompts) == 2 and all("claim X" in p for p in prompts)
    P.compress_children(llm, [("Hỏi gì?", "claim X", kids)], len, lambda t: np.array([vec[x] for x in t]), None, question_aware=True)
    assert len(prompts) == 4 and all("Câu hỏi cần trả lời: Hỏi gì?" in p for p in prompts[2:])  # GĐ6(3): cả prompt nén cụm

    # Tóm tắt cụm vẫn dài (1.500 ký tự mỗi cụm) và hai cụm có vector khác hẳn nhau, nên các vòng sau chỉ ra cụm một
    # phần tử (giữ nguyên): sau 3 vòng phải bỏ dần tóm tắt có điểm reranker thấp nhất
    backend = ScriptedBackend([(lambda p: "0000" in p, lambda p: "a" * 1500), (lambda p: True, lambda p: "b" * 1500)])
    llm2 = LLM(cache_path=tmp_path / "c2.sqlite", backend=backend)
    vec2 = vec | {"a" * 1500: [1.0, 0.0], "b" * 1500: [0.0, 1.0]}
    out, flags = P.compress_children(llm2, [("?", "claim X", kids)], len, lambda t: np.array([vec2[x] for x in t]),
                                     rerank=lambda pairs: [1.0 if t.startswith("b") else 0.0 for _, t in pairs])
    assert out == [["b" * 1500]] and flags == [True]
    assert backend.calls == [2]  # chỉ vòng 1 gọi LLM; vòng 2, 3 toàn cụm một phần tử


def test_coi_ranked_by_s3_score_skips_trials_and_reranker():
    # Full-q: điểm S3 c0 0,9 > c2 0,7 > c1 0,5; c1 là láng giềng của c0 nên bị loại. Không cần S5 (không có "trials")
    # và không gọi reranker.
    s = _graph()
    P.choose_claims_of_interest([s], None, by="s3")
    assert s["coi_scores"] == {"c0": 0.9, "c2": 0.7, "c1": 0.5}
    assert s["claims_of_interest"] == ["c0", "c2"]
    assert s["plans"]["c0"] == [[("c1", [])], [("c0", ["c1"])]]
    with pytest.raises(ValueError):
        P.choose_claims_of_interest([s], None, by="s6")


def test_build_context_without_claims_and_config_names():
    s = P.build_question_graph({**ROW, "claims": []}, {}, None, None)
    s |= {"claims_of_interest": [], "summaries": {}, "flat_summaries": {}}
    assert P.build_context(s, "A1", "đoạn") is None and P.build_context(s, "Full", "đoạn") is None
    assert P.build_context(s, "H", "đoạn") == "[1] đoạn"
    assert P.config_name("Full", 10, "T") == "Full-10" and P.config_name("A2", 5, "noT") == "A2-noT"
    assert P.config_name("Full", 5, "T", "s3") == "Full-q" and P.config_name("H", 10, "T", "s3") == "H-10-q"
    assert P.config_name("A1", 5, "T", "s3") == "A1"  # A1 không dùng claim of interest
    with pytest.raises(ValueError):
        P.build_context(s, "B2", "đoạn")
