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
