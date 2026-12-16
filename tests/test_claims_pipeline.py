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
