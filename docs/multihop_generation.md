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

## Chạy oracle trên 180 câu (14/12)

**Mục đích.** Kiểm tra đáp án mẫu và câu hỏi có trả lời được khi đã có đủ bằng chứng, và kiểm tra tập có phân biệt được việc truy xuất đoạn B hay không. Chưa phải kết quả của baseline hay CLAIMS.

**Thiết lập.** Qwen2.5-7B-Instruct-AWQ, vLLM 0.35.0, T4 (Colab), greedy, `max_tokens=256`, `max_model_len=8192`. Prompt dựng bằng `answer_prompt` và `format_context` trong `src/prompts.py`. Thử trước 20 câu (chọn ngẫu nhiên, seed 42), rồi chạy cả 180 câu. Ba điều kiện:
- **none**: không ngữ cảnh.
- **named**: chỉ đoạn chứa bằng chứng của bài được nêu tên (A).
- **oracle**: đoạn A và đoạn chứa bằng chứng của bài ẩn (B), không qua truy xuất.

Đoạn chọn là `named_chunk_id` và `hidden_chunk_id` trong `multihop_final.jsonl`, nên oracle ở đây chỉ gồm 2 đoạn, khác với "oracle 2 đoạn bằng chứng + 3 đoạn truy xuất" trong kế hoạch. Đoạn lệnh dựng prompt chạy trực tiếp, chưa có trong repo.

**Độ đo.** Tỉ lệ từ của đáp án mẫu có mặt trong câu trả lời (`\w+`, chữ thường). Độ đo thô, chỉ để sàng lọc; chưa phải judge ĐÚNG / MỘT PHẦN / SAI.

| Điều kiện | Recall trung bình | Câu dưới 0,4 | Câu từ 0,6 |
|---|---|---|---|
| none | 0,32 | 136 | 2 |
| named | 0,38 | 105 | 17 |
| oracle | 0,62 | 24 | 99 |

Trên 20 câu thử, tự đọc: oracle đúng hoặc gần đúng 17/20, none khoảng 2/20, named khoảng 7/20.

**Câu oracle thấp.** Đọc 22 câu thấp nhất, đối chiếu bằng chứng gốc với 092, 142, 003, 129, 090, 054, 038 (cộng 164, 029, 155 ở lượt thử 20 câu): đề và đáp án mẫu đều đúng, không sửa hay bỏ câu nào. Lỗi nằm ở model, chia ba kiểu:
- Trả lời "tài liệu không đề cập" dù đoạn A có mục được hỏi (092, 142, 003, 179).
- Chọn nhầm thực thể (129 chọn Candida thay vì nấm da chân, 090 trả lời ảo giác thay vì chóng mặt, 054 và 038 trả lời về thực thể đã nêu).
- Đúng thực thể nhưng sai phần sau (029, 042).

Các câu 174, 018, 017, 104, 009 điểm thấp chỉ do độ đo từ vựng, nội dung đúng. Câu 180: oracle đáp CT ngực, đáp án mẫu là X-quang; chưa kiểm tra đoạn B. Chưa đọc 158 câu còn lại.

**Hệ quả.** Tập phân biệt tốt: chỉ có đoạn A gần như không hơn không ngữ cảnh (0,38 so với 0,32), có đoạn B tăng lên 0,62. Lỗi còn lại ở oracle là lỗi suy ra thực thể từ chỉ dẫn vị trí, đúng chỗ cần đo ở CLAIMS.

**File** (Drive `outputs/`): `multihop_oracle180.json` (180 câu × 3 điều kiện, gồm câu trả lời; md5 `b0138c5a…`) và `multihop_oracle180_scores.tsv` (recall từng câu).

## Truy xuất và baseline trên 180 câu (14/12)

**Truy xuất.** Chạy đúng `python -m scripts.run_retrieval --splits multihop` (cùng cấu hình B2, dùng lại index bge-m3 của kho) trên Colab T4. Rerank 3.600 cặp mất 45 giây. Kết quả khớp bảng lọc rò rỉ cũ ở cả 180 câu (hạng bài được nêu tên sau rerank giống hệt, bài ẩn vẫn ngoài top-5), nên mã trong repo tái tạo được bước lọc. Đoạn bằng chứng của bài được nêu tên nằm trong top-5 ở 179/180 câu, của bài ẩn ở 0/180; trong top-10 sau rerank, bài ẩn xuất hiện ở 14/180 câu.

**Baseline** (`python -m scripts.run_baseline --split multihop`; Qwen2.5-7B-Instruct-AWQ, greedy, vLLM 0.35.0, T4; chạy thử 20 câu trước). Ngoài B0/B1/B2/B2-10 như val/test, có hai cấu hình riêng cho tập này:
- **Bstar**: đúng 2 đoạn bằng chứng (bài được nêu tên, rồi bài ẩn). Đây là mức trần khi truy xuất hoàn hảo.
- **B2g**: 2 đoạn bằng chứng + 3 đoạn B2 đầu tiên không trùng (trộn với đoạn gây nhiễu).

| Cấu hình | Recall TB | Câu dưới 0,4 | Câu từ 0,6 | Ngữ cảnh TB (ký tự) |
|---|---|---|---|---|
| B0 | 0,320 | 135 | 2 | 0 |
| B1 | 0,371 | 113 | 11 | 4.524 |
| B2 | 0,365 | 110 | 11 | 4.561 |
| B2-10 | 0,381 | 98 | 12 | 8.930 |
| Bstar | 0,626 | 25 | 101 | 1.841 |
| B2g | 0,608 | 32 | 99 | 4.566 |

Recall là tỉ lệ từ của đáp án mẫu có trong câu trả lời (độ đo thô như mục oracle ở trên, chưa phải judge). Không câu rỗng, không còn chữ Trung. Bstar tái lập con số oracle chạy riêng trước đó (0,626 so với 0,62).

**Nhận xét.** Truy xuất một lượt gần như không giúp: B2 chỉ hơn B0 0,045 điểm, và lấy top-10 chỉ thêm 0,016. Thêm 3 đoạn gây nhiễu vào 2 đoạn bằng chứng (B2g) làm giảm 0,018 so với Bstar. Khoảng cách B2 so với Bstar (0,26 điểm) là phần mà một cách dùng ngữ cảnh tốt hơn như CLAIMS có thể thu hẹp. Đó chính là câu hỏi RQ2 của đề tài. Đây là hệ quả của thiết kế tập (câu hỏi được lọc để bài ẩn không nằm trong top-5), nên không so trực tiếp với con số trên val/test.

**File** (Drive `outputs/multihop_baselines/`): 6 file câu trả lời `<cấu hình>_multihop.jsonl`, `retrieved_multihop.jsonl`, `runs/` (bm25, dense, rrf, rerank) và `llm_cache_multihop.sqlite`.

**Thời gian:** khoảng 35 phút (02:17 đến 02:52 theo giờ Colab) cho 1.080 prompt, gồm cả lúc nạp model.
