# Sinh câu hỏi multi-hop (bước 8, thay P9)

Chốt 13/12, **trước khi sinh**. Không sửa tiêu chí theo kết quả của Qwen.

- **Người sinh:** Claude Opus 5.5 (Anthropic), trong phiên Claude Code ngày 13/12/2026, đọc trực tiếp từng cặp trong `data/multihop_pairs.jsonl` (P7). Model sinh câu khác họ với Qwen (model trả lời), và khác model chấm.
- **Đầu ra:** v1 `data/multihop_raw.jsonl` (đã chuyển vào Drive `data/cu_v1/`), v2 `data/multihop_raw_v2.jsonl` → tập cuối `data/multihop_final.jsonl`; ghép và kiểm tra bằng `python -m scripts.build_multihop`.
- **Báo cáo phải ghi:** câu hỏi do LLM (Claude Opus 5.5) sinh và tự rà soát; **không có kiểm tra tay** (P5/N3 bỏ 14/12). Thay vào đó mọi câu phải qua kiểm tra tự động và kiểm tra rò rỉ truy xuất, xem mục *Bản v2* bên dưới. Tập dùng cho thực nghiệm là `data/multihop_final.jsonl`.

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

Mục tiêu khoảng 300 câu đạt từ 350 cặp. Sau khi P5/N3 lọc, còn khoảng 150 câu. (Kế hoạch ban đầu; thực tế xem *Bản v2*.)

## Kiểm tra tự động (`scripts/build_multihop.py`)

- Mọi cặp có đúng một bản ghi, và mỗi cặp bỏ có lý do.
- Câu hỏi không chứa `hidden_entity` (so không phân biệt hoa thường).
- `evidence_a` là chuỗi con của đoạn A, `evidence_b` là chuỗi con của đoạn B (sau khi gộp khoảng trắng).

## Kết quả (13/12)

- **169 câu đạt, 181 cặp bỏ** trên 350 cặp. Theo loại liên kết: thuốc–bệnh 47 đạt / 84 bỏ, bệnh–bộ phận 58 / 31, dược liệu–bệnh 64 / 66.
- Thấp hơn mục tiêu 300 vì hai lý do chính: thực thể cầu nối thường chỉ là một mục trong danh sách dài (chỉ định, tác dụng phụ, chống chỉ định), và nhiều cặp dùng chung đoạn B nên đáp án trùng cặp trước.
- File: `data/multihop_raw.jsonl` (169 câu, `mh_0001`…), `data/multihop_skipped.jsonl` (181 cặp kèm lý do), bản sinh theo lô ở `data/multihop_gen/batch_*.json`.
- Kiểm tra tự động chỉ bắt thực thể ẩn xuất hiện nguyên chữ; một số câu mô tả gián tiếp khá lộ (vd "bệnh lây qua nụ hôn", viết tắt "GBM"). P5/N3 cần để ý.

## Bản v2 (14/12): tập cuối `data/multihop_final.jsonl`, 180 câu

**Vì sao làm lại.** Claude tự chấm 169 câu v1 (13/12): 34 giữ, 16 nghi, 119 loại. Lỗi chính: câu hỏi mô tả thực thể ẩn bằng định nghĩa hay triệu chứng của nó ("tình trạng thận mất chức năng đột ngột" = suy thận cấp), nên chỉ bài B đã đủ trả lời, và BM25 lấy thẳng được bài B (86/119 câu loại có bài B trong top-5).

**Quy tắc v2.** Thực thể ẩn chỉ được chỉ tới qua **vị trí hoặc vai trò của nó trong đoạn A** ("một bệnh khác trong cùng danh sách", "tác dụng phụ được nêu ngay trước đau khớp", "bệnh được nêu trong ngoặc"). Không định nghĩa, không triệu chứng, không cơ chế, không gợi ý loại bệnh ("ở nam giới", "ở van tim"). Câu hỏi phụ (bước 2) diễn đạt chung, không chép cụm từ đặc trưng của đoạn B.

**Nguồn câu.** 75 câu từ v1 (giữ nguyên hoặc viết lại), 105 câu mới từ cặp bổ sung (`pair_articles --target 1000`, chỉ lấy cặp có bài ẩn chưa dùng). Cặp bổ sung có mã `mh_pair_nXXXX` trong `data/multihop_pairs_v2.jsonl` (350 cặp cũ + 157 cặp mới); bản sinh ở `data/multihop_gen_v2/batch_001.json` (cặp cũ) và `batch_002.json` (cặp mới). Tổng 262 câu thô qua `build_multihop` (`data/multihop_raw_v2.jsonl`).

**Lọc rò rỉ truy xuất** (chạy trên Colab T4, cùng cấu hình B2: BM25 + bge-m3 → RRF k=60 top-20 → bge-reranker-v2-m3 top-5; chỉ dùng câu hỏi làm truy vấn). Một câu **đạt** khi:
- bài ẩn **không** nằm trong top-5 của BM25, dense, RRF, và không nằm trong top-5 sau rerank (ngữ cảnh mà LLM thấy);
- bài được nêu tên nằm trong top-5 sau rerank.

Có 193/262 câu đạt. Câu trượt được viết lại một lượt theo quy tắc trên rồi đo lại; câu vẫn trượt thì bỏ. Mỗi bài ẩn giữ một câu (chọn câu có bài ẩn xếp hạng thấp nhất), còn **180 câu**. Thứ hạng từng câu: `data/multihop_leak_v2_selected.tsv` và trường `retrieval_rank` trong file cuối. BM25 trên Colab khớp đúng BM25 chạy local ở cả 180 câu.

**Kiểm tra tự động** (`scripts/build_multihop.py` rồi `scripts/finalize_multihop.py`): bằng chứng chép nguyên văn từ đoạn; tên, keyword, heading và tên trong ngoặc của bài ẩn không có trong câu hỏi; đáp án có nêu thực thể ẩn; bài ẩn và câu hỏi không trùng nhau; điều kiện rò rỉ ở trên.

**Kết quả.** 180 câu: thuốc–bệnh 87, dược liệu–bệnh 79, bệnh–bộ phận 14. Bài ẩn: 0/180 trong top-5 sau rerank (theo thiết kế); bài được nêu: 180/180 trong top-5 sau rerank. Nghĩa là với truy xuất một lượt bằng câu hỏi, B2 không bao giờ thấy bài thứ hai: tập này đo đúng khả năng nối bằng chứng xuyên bài.

**Hạn chế cần ghi trong báo cáo.** Tiêu chí lọc phụ thuộc chính bộ truy xuất của hệ thống (chọn câu mà B2 không lấy được bài ẩn), nên tập thiên về câu khó với truy xuất một lượt; so sánh giữa các cấu hình vẫn công bằng vì mọi cấu hình dùng cùng bộ truy xuất. Bệnh–bộ phận ít câu (14) vì loại liên kết này thường lộ bài ẩn. Không có người kiểm tra độc lập; độ đúng của đáp án dựa vào bằng chứng nguyên văn và Claude tự rà soát.
