from scripts.data_stats import gold_coverage


def test_gold_coverage_counts_article_and_single_chunk():
    chunks = [
        {"url": "a", "text": "Tiêu đề\n\nCâu một.   Câu hai."},
        {"url": "a", "text": "Câu ba."},
        {"url": "b", "text": "Câu một. Câu hai."},
    ]
    questions = [
        {"article_url": "a", "context": "Câu một. Câu hai."},  # nằm trọn một đoạn (khác khoảng trắng)
        {"article_url": "a", "context": "Câu hai. Câu ba."},  # vắt qua hai đoạn
        {"article_url": "c", "context": "Câu một."},  # bài không có trong kho
    ]
    assert gold_coverage(questions, chunks) == (2, 1)
