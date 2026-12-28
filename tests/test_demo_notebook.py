"""demo.ipynb: luồng hỏi đáp chạy trọn bằng model giả."""

import json
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pytest

from scripts.make_notebook_demo import OUT
from src.hop import keyword_index
from src.llm import LLM
from src.retrieval import BM25, tokenize
from tests.test_run_claims import FakeAux

CELLS = ["".join(c["source"]) for c in json.loads(OUT.read_text(encoding="utf-8"))["cells"] if c["cell_type"] == "code"]


def _chunk(doc, i, keyword, text):
    return {"chunk_id": f"{doc}_c{i}", "doc_id": doc, "url": "https://x/?a='b", "heading": keyword, "keyword": keyword,
            "section_title": "Mục <b>", "topic": "drug", "text": f"{keyword}\nMục <b>\n\n{text}"}


def _backend(convs, max_tokens, temperature):
    def reply(p):
        if p.startswith("Hãy trích xuất TOÀN BỘ"):
            return "CLAIM: Thuốc Alpha gây bệnh Beta gamma."
        if p.startswith("Bạn được cung cấp"):
            return "NO_ADDITIONAL_CLAIMS"
        if p.startswith("Hãy trích xuất đúng MỘT bộ ba"):
            return "SUBJECT: Alpha\nPREDICATE: gây\nOBJECT: Beta gamma"
        return "câu trả lời <script>"
    return [(reply(c[-1]["content"]), 1, 1) for c in convs]


@pytest.fixture
def demo(tmp_path):
    chunks = [_chunk("d1", i, "Thuốc Alpha", f"alpha trị ho số {i}") for i in range(6)] + \
             [_chunk("d2", i, "Beta gamma", f"nguyên nhân số {i}") for i in range(4)]
    chunk = {c["chunk_id"]: c for c in chunks}
    chunks_of = defaultdict(list)
    for c in chunks:
        chunks_of[c["doc_id"]].append(c["chunk_id"])
    worker = ThreadPoolExecutor(1)
    ns = {"CHUNK": chunk, "IDS": list(chunk), "CHUNKS_OF": chunks_of, "KEYWORDS": keyword_index(chunks),
          "BM": BM25([tokenize(c["text"]) for c in chunks]), "aux": FakeAux(), "WORKER": worker,
          "EMB": np.zeros((len(chunks), 64), np.float32),
          "llm": worker.submit(lambda: LLM(cache_path=tmp_path / "c.sqlite", backend=_backend)).result()}
    exec(next(c for c in CELLS if c.startswith("# demo: hệ thống")), ns)
    # Ô hiển thị cần matplotlib, networkx (có sẵn trên Kaggle, Colab; không có trong CI): bỏ hai import và không vẽ
    show = next(c for c in CELLS if c.startswith("# demo: hiển thị"))
    exec("\n".join(l for l in show.splitlines() if l not in ("import matplotlib.pyplot as plt", "import networkx as nx")), ns)
    yield ns
    worker.submit(ns["llm"]._db.close).result()
    worker.shutdown()


def test_ask_adds_mentioned_article_and_escapes(demo):
    seen = [demo["render"](r) for r in demo["ask"]("alpha trị ho?", compare=True)]
    assert len(seen) == 3 and "đang đọc" in seen[0]
    r = list(demo["ask"]("alpha trị ho?", compare=True))[-1]
    assert len(r["top5"]) == 5 and [c[:2] for c in r["used"][5:]] == ["d2"] * 3  # bài được nhắc tên, tối đa 3 đoạn
    assert set(r["compare"]) == {"Không có tài liệu", "5 đoạn thô", "CLAIMS (tóm tắt nhiều tầng)"} and r["summary"]
    assert "<script>" not in seen[-1] and "Mục <b>" not in seen[-1] and "Lấy thêm vì" in seen[-1]
    assert "10 claim liên quan nhất" in seen[-1]


@pytest.mark.parametrize("bad", ["", "   ", None, "a" * 501])
def test_ask_rejects_bad_question(demo, bad):
    with pytest.raises(ValueError):
        next(demo["ask"](bad))
