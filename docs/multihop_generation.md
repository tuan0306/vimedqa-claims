# Sinh câu hỏi multi-hop (bước 8, thay P9)

Chốt 13/12, **trước khi sinh**. Không sửa tiêu chí theo kết quả của Qwen.

- **Người sinh:** Claude Opus 5.5 (Anthropic), trong phiên Claude Code ngày 13/12/2026, đọc trực tiếp từng cặp trong `data/multihop_pairs.jsonl` (P7). Model sinh câu khác họ với Qwen (model trả lời), và khác model chấm.
- **Đầu ra:** `data/multihop_raw.jsonl`, ghép và kiểm tra bằng `python -m scripts.build_multihop`.
- **Báo cáo phải ghi:** câu hỏi do LLM sinh, rồi kiểm tra tay toàn bộ bởi 2 người độc lập (P5/N3, hướng dẫn Đ13).

## Tiêu chí cho mỗi cặp

Mỗi cặp có đoạn A, đoạn B và thực thể cầu nối. Thực thể chính của một bài được nhắc tới trong đoạn của bài kia.

1. **Chỉ nêu tên một thực thể** (`named_entity`): thực thể chính của bài có đoạn nhắc tới bài kia. **Không nêu** thực thể chính của bài còn lại (`hidden_entity`); câu hỏi chỉ mô tả gián tiếp nó qua quan hệ trong đoạn đầu ("tác dụng phụ về điện giải của X", "bệnh mà X được dùng để điều trị").
2. **Bắt buộc cần cả hai đoạn:** đáp án gồm một ý lấy từ đoạn của thực thể được nêu (bước 1: xác định thực thể ẩn) và một ý chỉ có ở đoạn kia (bước 2). Nếu chỉ một đoạn đã đủ để trả lời thì không đạt.
3. **Đáp án chỉ dựa trên hai đoạn:** không thêm kiến thức ngoài. Đáp án ngắn, một đến hai câu, nêu rõ thực thể ẩn.
4. **Bằng chứng nguyên văn:** `evidence_a` và `evidence_b` là một câu hoặc cụm chép nguyên văn từ đoạn A và đoạn B, đủ để chứng minh từng bước.
5. **Câu hỏi tự hiểu được, tiếng Việt tự nhiên:** không có "đoạn văn", "bài viết", "theo tài liệu".
6. **Bỏ cặp** (`status: "skip"`, ghi `skip_reason`) khi:
   - liên kết hời hợt: thực thể chỉ xuất hiện trong danh sách dài, không có quan hệ cụ thể;
   - đoạn kia không có thông tin gì thêm về thực thể cầu nối;
   - không đặt được câu hỏi mà không lộ thực thể ẩn.

Mục tiêu khoảng 300 câu đạt từ 350 cặp. Sau khi P5/N3 lọc, còn khoảng 150 câu.

## Kiểm tra tự động (`scripts/build_multihop.py`)

- Mọi cặp có đúng một bản ghi, và mỗi cặp bỏ có lý do.
- Câu hỏi không chứa `hidden_entity` (so không phân biệt hoa thường).
- `evidence_a` là chuỗi con của đoạn A, `evidence_b` là chuỗi con của đoạn B (sau khi gộp khoảng trắng).

## Kết quả (13/12)

- **169 câu đạt, 181 cặp bỏ** trên 350 cặp. Theo loại liên kết: thuốc–bệnh 47 đạt / 84 bỏ, bệnh–bộ phận 58 / 31, dược liệu–bệnh 64 / 66.
- Thấp hơn mục tiêu 300 vì hai lý do chính: thực thể cầu nối thường chỉ là một mục trong danh sách dài (chỉ định, tác dụng phụ, chống chỉ định), và nhiều cặp dùng chung đoạn B nên đáp án trùng cặp trước.
- File: `data/multihop_raw.jsonl` (169 câu, `mh_0001`…), `data/multihop_skipped.jsonl` (181 cặp kèm lý do), bản sinh theo lô ở `data/multihop_gen/batch_*.json`.
- Kiểm tra tự động chỉ bắt thực thể ẩn xuất hiện nguyên chữ; một số câu mô tả gián tiếp khá lộ (vd "bệnh lây qua nụ hôn", viết tắt "GBM"). P5/N3 cần để ý.
