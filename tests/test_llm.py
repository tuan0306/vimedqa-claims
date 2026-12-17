import pytest

from src.llm import LLM, CacheMiss


class FakeBackend:
    """Backend giả: trả lời bằng nội dung user, đếm số hội thoại đã sinh."""

    def __init__(self):
        self.calls = []

    def __call__(self, convs, max_tokens, temperature):
        self.calls.append(len(convs))
        return [(f"đáp: {c[-1]['content']}", 10, 3) for c in convs]


@pytest.fixture
def cache(tmp_path):
    return tmp_path / "cache.sqlite"


def test_second_call_uses_cache(cache):
    fake = FakeBackend()
    llm = LLM(cache_path=cache, backend=fake)
    assert llm.generate(["Thuốc này trị gì?"]) == ["đáp: Thuốc này trị gì?"]
    assert llm.generate(["Thuốc này trị gì?"]) == ["đáp: Thuốc này trị gì?"]
    assert fake.calls == [1]


def test_order_kept_and_duplicates_generated_once(cache):
    fake = FakeBackend()
    llm = LLM(cache_path=cache, backend=fake)
    llm.generate(["b"])
    out = llm.generate(["a", "b", "a", "c"])
    assert out == ["đáp: a", "đáp: b", "đáp: a", "đáp: c"]
    assert fake.calls == [1, 2]  # lần 2 chỉ sinh "a" và "c"


def test_params_and_system_change_key(cache):
    fake = FakeBackend()
    llm = LLM(cache_path=cache, backend=fake)
    llm.generate(["x"], max_tokens=100)
    llm.generate(["x"], max_tokens=200)
    llm.generate(["x"], max_tokens=200, system="Khác")
    assert fake.calls == [1, 1, 1]


def test_cache_persists_and_cache_only(cache):
    LLM(cache_path=cache, backend=FakeBackend()).generate(["có sẵn"])
    local = LLM(cache_path=cache, cache_only=True)
    assert local.generate(["có sẵn"]) == ["đáp: có sẵn"]
    with pytest.raises(CacheMiss):
        local.generate(["có sẵn", "chưa có"])


def test_usage_counts_tokens(cache):
    llm = LLM(cache_path=cache, backend=FakeBackend())
    llm.generate(["a", "b"])
    assert llm.usage() == {"calls": 2, "in_tokens": 20, "out_tokens": 6}



def test_cache_key_marks_cjk_handling(cache):
    import json, sqlite3
    LLM(cache_path=cache, backend=FakeBackend()).generate(["x"])
    params = json.loads(sqlite3.connect(cache).execute("SELECT params FROM cache").fetchone()[0])
    assert params["cjk"] == "retry_vi_sample4_then_cut"


def test_fix_cjk_picks_first_clean_sample_else_cuts():
    from src.llm import CJK_TEXT, VI_ONLY, fix_cjk
    assert CJK_TEXT.search("tiền史") and CJK_TEXT.search("，") and not CJK_TEXT.search("Người có tiền sử – “ạ”")
    convs = [[{"role": "user", "content": q}] for q in ("a", "b", "c")]
    first = [("Tốt.", 5, 2), ("Người có tiền史", 5, 4), ("Bệnh 史", 5, 3)]
    seen = []

    def sample(cs):
        seen.append(cs)
        return [[("tiền史", 6, 2), ("Người có tiền sử dị ứng.", 6, 6)],  # câu b: mẫu thứ 2 sạch
                [("Vẫn sai 史记", 6, 4), ("Sai nữa 史", 6, 3)]]           # câu c: không mẫu nào sạch -> cắt mẫu đầu

    assert fix_cjk(convs, first, sample) == [("Tốt.", 5, 2), ("Người có tiền sử dị ứng.", 6, 6), ("Vẫn sai", 6, 4)]
    assert seen == [[[{"role": "user", "content": "b" + VI_ONLY}], [{"role": "user", "content": "c" + VI_ONLY}]]]
    assert convs[1] == [{"role": "user", "content": "b"}]  # không sửa hội thoại gốc (khóa cache vẫn theo prompt gốc)
    assert fix_cjk(convs, [("x", 1, 1)] * 3, sample) == [("x", 1, 1)] * 3 and len(seen) == 1


def test_token_counts_from_cache(cache):
    llm = LLM(cache_path=cache, backend=FakeBackend())
    llm.generate(["a"], max_tokens=100)
    assert llm.token_counts(["a", "b", "a"], max_tokens=100) == [(10, 3), None, (10, 3)]
    assert llm.token_counts(["a"], max_tokens=200) == [None]  # khác tham số là khác khóa cache


def test_generated_counts_only_this_instance(tmp_path):
    # Hai đối tượng cùng một file cache (như hai worker): usage() đếm cả bảng, generated chỉ đếm phần mình sinh
    cache = tmp_path / "c.sqlite"
    a, b = LLM(cache_path=cache, backend=FakeBackend()), LLM(cache_path=cache, backend=FakeBackend())
    a.generate(["x", "y"])
    b.generate(["z", "x"])  # "x" lấy từ cache, không tính
    assert a.generated["calls"] == 2 and b.generated["calls"] == 1
    assert a.usage()["calls"] == b.usage()["calls"] == 3
