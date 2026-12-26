from scripts.analyze_robustness import cue, roots_without_fuzzy_merge, tree_share


def test_cue_looks_only_at_the_clause_naming_the_hidden_entity():
    assert cue("Tác dụng phụ được nêu đầu tiên của X là gì; có cần điều trị không?") == "VI_TRI"
    assert cue("X trị ho và một bệnh khác trong cùng danh sách; bệnh này do đâu?") == "LOAI_TRU"
    assert cue("X chữa một bệnh mạn tính; triệu chứng đầu tiên là gì, có gì khác?") == "NOI_DUNG"


def test_roots_without_fuzzy_merge_and_tree_share():
    # c0, c1 chỉ chung nút nhờ gộp mờ ("ung thư vú" với "ung thư tử cung"); c2 chung tên thật với c0
    claims = [{"claim_id": f"c{i}", "subject": s, "object": o} for i, (s, o) in
              enumerate((("A", "ung thư vú"), ("B", "ung thư tử cung"), ("a.", "C")))]
    g = {"claims": claims, "coi_scores": {"c0": 3.0, "c1": 2.0, "c2": 1.0}, "layers": {"c0": [["c2"], ["c0"]]}}
    assert roots_without_fuzzy_merge(g) == ["c0", "c1"]
    assert tree_share(g) == (2, 3)
