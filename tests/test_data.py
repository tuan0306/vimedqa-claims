import unicodedata
from collections import Counter

import pytest

from src.data import (
    build_chunks,
    chunk_section,
    normalize_text,
    parse_python_literal,
    read_jsonl,
    stratified_sample,
    write_jsonl,
)


def _make_qa_rows(n_articles_per_topic: int = 12, q_per_article: int = 3) -> list[dict]:
    topics = ["body-part", "disease", "drug", "medicine"]
    rows = []
    idx = 0
    for t_i, topic in enumerate(topics):
        for a_i in range(n_articles_per_topic):
            url = f"https://youmed.vn/tin-tuc/{topic}-{a_i}/"
            for q_i in range(q_per_article):
                rows.append(
                    {
                        "question_idx": f"{topic}_{idx}",
                        "question": f"Câu hỏi {q_i} về {topic} bài {a_i}?",
                        "answer": f"Đáp án {idx}.",
                        "context": f"Đoạn ngữ cảnh {idx}.",
                        "title": f"Mục {q_i}",
                        "keyword": f"Từ khóa {a_i}",
                        "topic": t_i,  # giả lập ClassLabel int như trên HF
                        "article_url": url,
                        "author": "Bác sĩ A",
                        "author_url": "https://youmed.vn/tin-tuc/bac-si/a/",
                    }
                )
                idx += 1
    return rows


def test_normalize_text_converts_nfd_to_nfc():
    nfd = unicodedata.normalize("NFD", "Thuốc giảm đau hạ sốt tiếng Việt")
    nfc = unicodedata.normalize("NFC", "Thuốc giảm đau hạ sốt tiếng Việt")
    assert nfd != nfc
    assert normalize_text(nfd) == nfc
    assert unicodedata.is_normalized("NFC", normalize_text(nfd))


def test_parse_python_literal_handles_repr_and_empty():
    raw = "[{'title': 'Công dụng', 'content': ['Giảm đau.', 'Hạ sốt.']}]"
    parsed = parse_python_literal(raw)
    assert parsed == [{"title": "Công dụng", "content": ["Giảm đau.", "Hạ sốt."]}]
    assert parse_python_literal("") == []
    assert parse_python_literal(None) == []


def test_chunk_section_no_text_loss_and_overlap():
    sentences = [f"Câu số {i} mô tả chi tiết cơ chế tác dụng của thuốc paracetamol trong gan." for i in range(40)]
    section = " ".join(sentences)
    chunks = chunk_section(section, max_chars=300, overlap=80)

    assert len(chunks) > 1
    assert all(len(c) <= 300 for c in chunks)
    for sent in sentences:
        assert any(sent in c for c in chunks), f"Bị mất câu: {sent}"
    assert any(
        chunks[i].split(". ")[-1].rstrip(".") in chunks[i + 1]
        for i in range(len(chunks) - 1)
    )


def test_chunk_section_long_single_sentence_no_loss():
    words = [f"từ_{i}" for i in range(200)]
    long_sent = " ".join(words)
    chunks = chunk_section(long_sent, max_chars=150, overlap=30)
    assert len(chunks) > 1
    assert all(len(c) <= 150 for c in chunks)
    joined = " ".join(chunks)
    for w in words:
        assert w in joined


def test_build_chunks_schema_unique_ids_and_header():
    articles = [
        {
            "document_id": "0",
            "keyword": "Paracetamol",
            "url": "https://youmed.vn/tin-tuc/paracetamol/",
            "topic": "drug",
            "heading": unicodedata.normalize("NFD", "Thuốc Paracetamol"),
            "abstract": "['Paracetamol là thuốc giảm đau, hạ sốt phổ biến.']",
            "sections": repr(
                [
                    {
                        "title": "Liều dùng",
                        "content": [
                            "Người lớn uống 500mg mỗi 4 đến 6 giờ. " * 25,
                            "Không dùng quá 4g mỗi ngày.",
                        ],
                    }
                ]
            ),
        },
        {
            "document_id": "1",
            "keyword": "Viêm họng",
            "url": "https://youmed.vn/tin-tuc/viem-hong/",
            "topic": "disease",
            "heading": "Bệnh viêm họng",
            "abstract": "[]",
            "sections": "[{'title': 'Triệu chứng', 'content': ['Đau rát cổ họng và ho khan.']}]",
        },
    ]

    chunks = build_chunks(articles, max_chars=400, overlap=80)
    assert len(chunks) >= 3

    required = {"chunk_id", "doc_id", "url", "topic", "section_title", "text"}
    ids = [c["chunk_id"] for c in chunks]
    assert len(ids) == len(set(ids))
    for ch in chunks:
        assert required.issubset(ch.keys())
        assert unicodedata.is_normalized("NFC", ch["text"])
        assert ch["heading"] in ch["text"]
        if ch["section_title"]:
            assert ch["section_title"] in ch["text"]


def test_build_chunks_rejects_duplicate_doc_id():
    dup = {
        "document_id": "0",
        "keyword": "A",
        "url": "https://youmed.vn/a/",
        "topic": "drug",
        "heading": "Bài A",
        "abstract": "['Tóm tắt A.']",
        "sections": "[]",
    }
    with pytest.raises(ValueError, match="Trùng chunk_id"):
        build_chunks([dup, dup])


def test_stratified_sample_deterministic_and_one_per_article():
    rows = _make_qa_rows(n_articles_per_topic=15, q_per_article=3)
    s1 = stratified_sample(rows, per_topic=10, seed=42, max_per_article=1)
    s2 = stratified_sample(list(reversed(rows)), per_topic=10, seed=42, max_per_article=1)

    assert len(s1) == 40
    assert s1 == s2

    topic_counts = Counter(r["topic"] for r in s1)
    assert topic_counts == {"body-part": 10, "disease": 10, "drug": 10, "medicine": 10}

    urls = [r["article_url"] for r in s1]
    assert len(urls) == len(set(urls))


def test_stratified_sample_relaxes_to_two_per_article_when_needed():
    rows = _make_qa_rows(n_articles_per_topic=6, q_per_article=3)
    sample = stratified_sample(rows, per_topic=10, seed=42, max_per_article=1)
    assert len(sample) == 40
    url_counts = Counter(r["article_url"] for r in sample)
    assert max(url_counts.values()) <= 2


def test_jsonl_roundtrip(tmp_path):
    records = [{"id": 1, "text": "Tiếng Việt có dấu"}]
    p = tmp_path / "sub" / "out.jsonl"
    assert write_jsonl(records, p) == 1
    assert read_jsonl(p) == records


def test_build_chunks_same_document_id_across_topics_unique():
    a1 = {
        "document_id": "0",
        "keyword": "A",
        "url": "https://youmed.vn/a/",
        "topic": "body-part",
        "heading": "Bài A",
        "abstract": "['Tóm tắt A.']",
        "sections": "[]",
    }
    a2 = {
        "document_id": "0",
        "keyword": "B",
        "url": "https://youmed.vn/b/",
        "topic": "disease",
        "heading": "Bài B",
        "abstract": "['Tóm tắt B.']",
        "sections": "[]",
    }
    chunks = build_chunks([a1, a2])
    assert [c["doc_id"] for c in chunks] == ["body-part_0", "disease_0"]
    assert [c["chunk_id"] for c in chunks] == ["body-part_0_s00_c00", "disease_0_s00_c00"]


def test_write_jsonl_uses_lf_on_every_os(tmp_path):
    from src.data import write_jsonl
    p = tmp_path / "x.jsonl"
    write_jsonl([{"a": "Việt"}, {"b": 2}], p)
    assert p.read_bytes() == '{"a": "Việt"}\n{"b": 2}\n'.encode("utf-8")
