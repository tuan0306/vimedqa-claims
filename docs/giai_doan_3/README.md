# Giai đoạn 3: Từ phân tích lỗi đến phương pháp cải tiến

**Thời gian:** 18/12 – 27/12/2026 (viết báo cáo 24/12 – 30/12 chạy song song từ 24/12). **Người làm:** Tuấn.

**Mục tiêu:** khi xong giai đoạn này, nhóm có:
- bảng kết quả chính của CLAIMS gốc trên test 400 và multi-hop (đã khóa 17/12, không đổi);
- **một phương pháp cải tiến của nhóm**, thiết kế từ các lỗi đã đo được, chọn trên tập phát triển và đánh giá **một lần** trên tập đánh giá;
- bảng đo mất thông tin dọc pipeline (RQ3), ví dụ định tính, và đủ số liệu cho báo cáo 4 trang.

**Không thuộc giai đoạn này:** viết báo cáo (24/12 – 30/12), đóng gói nộp bài.

Quyết định chung vẫn ở `experiment_plan.md`; file này mô tả bằng chứng, phương pháp, quy trình và thứ tự làm.

---

## 1. Bằng chứng: CLAIMS hỏng ở đâu (đo 18/12)

Số liệu từ output thật: val 100 (Kaggle v11), multi-hop 180 (Kaggle `vimedqa-05-multihop` v2), nhãn judge-v2, cache LLM có prompt thật (`outputs/kaggle05_v2_full/claims_outputs.zip`). Tái lập: `python -m scripts.analyze_val`, `python -m scripts.analyze_multihop`; phần đo mất thông tin sẽ gom vào `scripts/analyze_loss.py` (việc T1).

### 1.1 Kết quả chính (tỉ lệ ĐÚNG)

| Tập | B0 | B2 | B2-10 | A1 | A2 | Full | Full-q | H | R(H) | B2g | Fullg | B\* |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| val 100 | 0,31 | 0,81 | – | 0,76 | 0,76 | 0,64 | 0,71 | 0,83 | 0,83 | – | – | 0,87 |
| multi-hop 180 | 0,13 | 0,23 | 0,27 | 0,22 | 0,22 | 0,19 | 0,19 | 0,29 | 0,28 | 0,72 | 0,37 | 0,77 |

Multi-hop, 4 phép so chính (Holm): không phép nào có ý nghĩa (B2→Full −4,4; B2→H +5,6; A2→Full −3,3; Full→Full-q +0,6 điểm). Khám phá: **B2g→Fullg −35 điểm (71/8 câu, p < 0,001)**, Full→H +10 (p = 0,004), B2→B2g +49.

### 1.2 Độ đo dùng để định vị lỗi

**Độ phủ đáp án** của một văn bản = tỉ lệ âm tiết của đáp án mẫu (bỏ âm tiết đã có trong câu hỏi; tách bằng `src.retrieval.tokenize`) xuất hiện trong văn bản đó. Là độ đo gần đúng, có sàn nhiễu (multi-hop: ngữ cảnh B2 không chứa bằng chứng vẫn phủ 0,61 do từ y khoa chung), nên **chỉ so tương đối giữa các bước trên cùng tập đoạn**.

### 1.3 Mất thông tin theo từng bước

| Bước | Full (val) | Fullg (multi-hop) |
|---|---|---|
| Đoạn văn đầu vào | 0,95 | 0,98 |
| S1: mọi claim | 0,90 | 0,92 |
| S4–S6: top-10 claim | 0,76 | **0,38** |
| S7: cây quanh claim of interest | 0,86 | **0,70** |
| S8: tóm tắt (= ngữ cảnh) | **0,76** | **0,61** |

Trung bình 57 claim/câu (val), 65 (multi-hop); 3,5–3,7 claim of interest; cây phủ khoảng 70% số claim.

### 1.4 Bước tóm tắt bỏ thông tin theo độ sâu

Âm tiết đáp án xuất hiện lần đầu ở tầng d của cây (0 = claim of interest), tỉ lệ còn trong bản tóm tắt:

| Tầng | 0 | 1 | 2 | 3 | 4+ |
|---|---|---|---|---|---|
| val (Full) | 99% | 72% | 53% | 34% | 20% |
| multi-hop (Fullg) | 100% | 70% | 42% | 32% | 32% |

Kiểm ở mức prompt (mhf_009, cache LLM): claim "Corticosteroid đường tiêm có thể gây mất ngủ" có vào các prompt S8, còn ở vài tóm tắt tầng giữa, mất ở tóm tắt gốc. **Dữ liệu truyền đúng; mất là do cơ chế.** Prompt 5 (`layer_prompt`) không có câu hỏi (đúng thiết kế bài báo).

### 1.5 Bước trả lời không phải nút thắt

Tỉ lệ ĐÚNG theo độ phủ của ngữ cảnh:

| | phủ < 0,5 | 0,5–0,8 | ≥ 0,8 |
|---|---|---|---|
| Full (val) | 0,21 (14 câu) | 0,59 (34) | 0,79 (52) |
| B2 (val) | – (1) | 0,75 (8) | 0,82 (91) |
| Fullg (multi-hop) | 0,15 (66) | 0,33 (63) | **0,71 (51)** |
| B2g (multi-hop) | – | – | 0,72 (180) |

Khi thông tin còn, CLAIMS trả lời ngang baseline. **Toàn bộ phần kém đến từ mất thông tin.** *(Sửa 21/12: kết luận này quá mạnh. Đo bằng nhãn đủ / không đủ ở GĐ5, khi cả hai ngữ cảnh đều đủ Full vẫn kém B2 8,3 điểm; mất thông tin chiếm khoảng 2/3 khoảng cách. Xem `docs/giai_doan_5/README.md`, 12.2.)*

### 1.6 Đồ thị đã chứa cầu nối mà truy xuất bỏ lỡ

- Tập multi-hop được lọc để bài ẩn **không bao giờ** vào top-5 (`multihop_generation.md`, Bản v2), nên mọi cấu hình chạy trên đoạn B2 không có bằng chứng; B2 đúng 0,23 phần lớn nhờ kiến thức sẵn có (B0 0,13).
- Tên thực thể ẩn có trong **claim tách từ 5 đoạn B2 ở 170/180 câu**, là **nút đồ thị ở 160/180 câu**; thực thể ẩn trùng `keyword` của bài ẩn ở 180/180 câu.
- Thử thô (không model): bài có `keyword` (≥ 2 âm tiết, không có trong câu hỏi) xuất hiện trong văn bản claim, xếp theo số claim nhắc tới → bài ẩn ở **top-3: 118/180, top-5: 151/180**, khoảng 10 ứng viên/câu. Chỉ khớp đúng tên nút: 69/180, khoảng 4 ứng viên/câu.

### 1.7 Những thứ đã kiểm và không giúp

- Dùng lại tóm tắt thử S5 (Prompt 4, có câu hỏi) làm ngữ cảnh: độ phủ 0,60, ngang S8 (0,61).
- Full-q (xếp claim of interest theo điểm S3): ngang Full trên cả hai tập.
- Thêm đoạn (B2-10): val kém B2, multi-hop +4 không có ý nghĩa; Full-10 kém nhất trên val (0,59).

## 2. Nguyên nhân gốc

1. **Nén khi không có áp lực độ dài.** CLAIMS tóm tắt để vừa ngữ cảnh khi có nhiều tài liệu dài. Ở đây 5 đoạn khoảng 4.500 ký tự (khoảng 1.500 token), vừa thoải mái cửa sổ 8.192 token. Mọi phép thay đoạn văn bằng bản nén chỉ có thể mất thông tin; số đo 1.3–1.5 xác nhận.
2. **Tóm tắt xoay quanh claim of interest, không theo câu hỏi**, nên thông tin càng xa gốc càng dễ bị bỏ (1.4); bước nhảy của câu multi-hop thường nằm ở tầng xa.
3. **Trên multi-hop, nút thắt là truy xuất** (B2 0,23 so với B2g 0,72), mà CLAIMS gốc chỉ biến đổi đoạn đã truy xuất, không lấy thêm bằng chứng. Trong khi đó đồ thị đã chứa cầu nối (1.6): **CLAIMS phát hiện được bước nhảy nhưng không dùng nó.**

Hệ quả cho thiết kế: phương pháp cải tiến phải (a) **không thay** đoạn văn bằng bản nén, chỉ **thêm** vào; (b) dùng đồ thị để **lấy thêm bằng chứng** chứ không chỉ để tóm tắt.

> **Sửa 18/12 (GĐ4, `docs/giai_doan_4/README.md` mục 2.1; giữ câu cũ ở trên để lưu lịch sử).** Điểm 3 và ý (b): lớp claim của CLAIMS chứa cầu nối, nhưng văn bản gốc cũng chứa, nên phát hiện cầu nối **không cần đồ thị**. Cùng `link_docs`, bài ẩn vào 10 bài ứng viên đầu ở eval 120: quét claim 112, quét thẳng 5 đoạn B2 (P-hop) 114, chỉ khớp tên nút đồ thị 46 (dev 60: 54 / 57 / 23). Câu đúng là "truy xuất bỏ sót bài thứ hai, và tên bài đó có sẵn trong văn bản đã truy xuất", không phải "CLAIMS phát hiện được bước nhảy". Tái lập: `python -m scripts.analyze_hop_eval` (phần GĐ4).

## 3. Phương pháp cải tiến

Tên làm việc: **CLAIMS-Hop**. Ý tưởng: đồ thị claim cục bộ đóng vai trò **bộ phát hiện thực thể cầu nối** cho một bước truy xuất thứ hai; ngữ cảnh cuối giữ nguyên đoạn văn, thêm đoạn của bước nhảy và (tùy chọn) bản tóm tắt. Cùng hướng với truy xuất nhiều bước dựa trên đồ thị (HippoRAG, Gutiérrez et al., 2024/2025; IRCoT, Trivedi et al., 2023): phải trích dẫn, không tuyên bố ý tưởng mới; đóng góp của nhóm là áp dụng và đo trên dữ liệu y khoa tiếng Việt, cùng phân tích vì sao CLAIMS gốc không làm được.

> **Sửa 18/12 (GĐ4, mục 2.1 và Q11; giữ câu cũ ở trên để lưu lịch sử).** "Đồ thị claim cục bộ đóng vai trò bộ phát hiện thực thể cầu nối" không đúng với cài đặt: `link_docs` chỉ quét **văn bản claim**, không dùng cạnh, nút sau gộp UPGMA, claim of interest hay tóm tắt; quét đoạn B2 cho ứng viên tương đương (114 so với 112/120 câu eval). Mô tả đúng: **"B2 + bước nhảy theo tên bài được nhắc trong claim"**; trong báo cáo không gọi là cải tiến "của CLAIMS" theo nghĩa nhờ đồ thị. Tên "CLAIMS-Hop" chỉ dùng nội bộ.

### 3.1 Các cấu hình mới

| Mã | Ngữ cảnh | Kiểm giả thuyết |
|---|---|---|
| **B2+hop** | 5 đoạn B2, rồi N đoạn của bước nhảy | Cầu nối từ đồ thị lấy lại được bằng chứng mà truy xuất bỏ lỡ |
| **B2+S** | 5 đoạn B2, rồi các bản tóm tắt Full | Thêm tóm tắt (không thay đoạn) có giúp không; mở rộng H từ đoạn top-1 lên cả 5 đoạn |
| **B2+hop+S** | 5 đoạn B2, N đoạn bước nhảy, tóm tắt Full | Kết hợp |
| Full-qf (tùy chọn) | Như Full, Prompt 5 có thêm câu hỏi | Chặn mất theo độ sâu (1.4); chỉ làm nếu còn thời gian |

Tất cả dùng cùng prompt trả lời (`answer_prompt`), cùng LLM, giải mã greedy; chặn ngữ cảnh ở `MAX_CONTEXT_CHARS` (16.000 ký tự), khi vượt thì bỏ phần tóm tắt trước, rồi đoạn bước nhảy hạng thấp, **không bao giờ bỏ 5 đoạn B2**.

### 3.2 Thuật toán bước nhảy (B2+hop)

Đầu vào có sẵn: claim S1 của 5 đoạn B2 (`claims/claims_T.jsonl`, `question_claims_T_<split>_k5.jsonl`), kho đoạn `data/chunks.jsonl`.

1. **Chỉ mục keyword:** `keyword` của mọi bài trong kho, chuẩn hóa bằng `tokenize`, giữ keyword ≥ 2 âm tiết (keyword 1 âm tiết gây quá nhiều ứng viên nhiễu: 1.6). Ánh xạ keyword → doc_id.
2. **Liên kết thực thể:** với mỗi claim của câu hỏi, tìm keyword xuất hiện như một cụm âm tiết trọn vẹn trong văn bản claim. Bỏ keyword có trong câu hỏi (thực thể được nêu tên, đã truy xuất được) và bài đã có trong top-5.
3. **Xếp bài ứng viên:** điểm = số claim nhắc tới bài (cầu nối được nhiều claim nhắc là cầu nối mạnh); hòa thì theo điểm S3 cao nhất của các claim nhắc tới. Giữ M bài đầu.
4. **Chọn đoạn:** mọi đoạn của M bài, chấm bằng reranker `bge-reranker-v2-m3` (logit, như S3) với truy vấn Q; giữ N đoạn điểm cao nhất.
5. **Cổng (tùy chọn):** chỉ thêm đoạn có logit > g. Cần cho câu một bước (val/test) nếu bước nhảy làm nhiễu.

Không có lời gọi LLM nào trước bước trả lời, nên rẻ: chỉ reranker và một lượt S9.

**Tham số chọn trên tập phát triển** (mục 4), lưới nhỏ, đặt trước:
- M ∈ {3, 5}; N ∈ {1, 2};
- truy vấn Q ∈ {câu hỏi; câu hỏi + văn bản claim nhắc tới bài (claim cầu nối)};
- cổng g ∈ {không cổng; ngưỡng chọn trên val}.

**Lệch khỏi lưới đặt trước (ghi 18/12):** khi đo recall trên dev 60, lưới được mở rộng thành M ∈ {3, 5, 10}, N ∈ {1, 2, 3} vì M = 10 phủ thêm nhiều bài ẩn (trần 54/60 so với 47/60 ở M = 5). Việc mở rộng chỉ dựa trên dev, trước khi chạy tập đánh giá. Truy vấn Q = câu hỏi tốt hơn Q = câu hỏi + claim ở mọi ô; không dùng cổng (val không mất có ý nghĩa). Hai cấu hình đưa sang bước trả lời: M5 N2 (recall 32/60) và M10 N3 (38/60). Bảng: `docs/experiment_plan.md`, Chốt GĐ3.

Thứ tự chọn: trước hết đo **truy xuất** trên tập dev multi-hop (recall@N của đoạn bằng chứng ẩn `hidden_chunk_id`, không cần LLM hay judge), chọn (M, N, Q) tốt nhất; sau đó mới chạy trả lời và judge cho vài cấu hình còn lại.

### 3.3 Kỳ vọng và trần

- Multi-hop: trần là B2g (0,72). Nếu bước nhảy đưa đoạn bằng chứng ẩn vào ở khoảng 60% số câu (ước theo 1.6), kỳ vọng thô 0,23 + 0,6 × (0,72 − 0,23) ≈ 0,5.
- ViMedAQA: trần B\* 0,89, B2 0,815; tối đa còn khoảng 7 điểm. Mục tiêu: **không kém B2** (cổng g bảo vệ), có thể nhỉnh nhờ B2+S.

## 4. Quy trình để kết quả hợp lệ

### 4.1 Chia tập

| | Tập phát triển (được thử, chỉnh) | Tập đánh giá (chạy **một lần**) |
|---|---|---|
| Một bước | val 100 | test 400 (và tập sạch 316) |
| Multi-hop | 60 câu: 20 câu đã xem ở lượt thử (`*_multihop_n20.jsonl`) + 40 câu lấy ngẫu nhiên (seed 42) từ 160 câu còn lại | 120 câu còn lại |

File chia: `data/multihop_split.json` (`{"dev": [...], "eval": [...]}`), tạo một lần bằng script, commit vào repo trước khi chạy bất cứ thứ gì của mục 3. Đánh giá trên 120 câu: CI khoảng ±8–9 điểm, đủ cho chênh lệch kỳ vọng (≥ 15 điểm); chênh lệch nhỏ hơn không kết luận.

**Ghi trung thực trong báo cáo:** hướng B2+hop được gợi ý từ phân tích tổng hợp trên cả 180 câu (1.6) trước khi chia tập; chỉ **tham số** được chọn trên dev. Đây là giới hạn, nêu ở phần Limitations.

### 4.2 Chốt trước khi chạy tập đánh giá

Sau khi chọn xong trên dev, ghi vào `experiment_plan.md` (mục Mốc quyết định, ngày 20/12) **trước** khi chạy test/eval:
- cấu hình cuối (một cấu hình chính "Ours", tối đa một cấu hình phụ), giá trị M, N, Q, g;
- commit hash của code sẽ chạy;
- phép so chính của phần cải tiến (hiệu chỉnh Holm trong nhóm này): **Ours vs B2** (test 400), **Ours vs B2** (multi-hop eval 120), **Ours vs Full** (multi-hop eval 120). Các phép khác là khám phá.

Sau khi đã chạy tập đánh giá: không sửa code, prompt, tham số. Kết quả nào cũng báo, kể cả âm.

### 4.3 Báo cáo hai lớp

1. **CLAIMS gốc** (tái hiện bài báo, quyết định khóa 17/12): bảng chính test 400, multi-hop 180, 4 phép so chính.
2. **Phân tích lỗi** (mục 1) → **CLAIMS-Hop** (mục 3): bảng trên tập đánh giá, so với B2, Full, trần B2g/B\*.

Kết quả cũ không bị bỏ: nó là mốc để đo mức cải tiến, và phân tích lỗi là cầu nối giữa hai lớp.

### 4.4 Đánh giá toàn diện: nguồn thiên lệch và cách chặn (18/12)

| Nguồn thiên lệch | Cách chặn | Trạng thái |
|---|---|---|
| Chọn tham số trên chính tập báo cáo | (M, N, truy vấn) chọn trên dev bằng recall đoạn ẩn, không dùng judge; eval chỉ chạy một lần sau khi chốt (4.2) | M5N2, M10N3 chọn từ bảng recall dev 60 (mục 3.2); eval chưa đụng |
| Đã nhìn multi-hop 180 trước khi chia | Ghi rõ trong báo cáo; số chính của GĐ3 chỉ lấy trên eval 120 | Công khai |
| So khác phiên bản vLLM | Mọi cấu hình đưa vào bảng chạy vLLM 0.34.0 trên Kaggle (quyết định 8 GĐ2); notebook 07 sinh lại B2 và B2+S trong cùng lượt với B2+hop | Đúng cho val, test, multi-hop |
| Chỉ một độ đo, và judge là LLM | Báo kèm ROUGE-L, BLEU-4, BERTScore (`scripts/run_metrics.py`, `outputs/metrics/metrics.csv`), tỉ lệ ĐÚNG lẫn ĐÚNG + MỘT PHẦN, CI bootstrap 95%, độ dài câu trả lời | ROUGE-L, BLEU xong cho 30 cấu hình; BERTScore chạy trên Kaggle |
| Judge lệch so với người | Mẫu chấm tay mù, phân tầng theo (tập, cấu hình), seed 42, không có tên cấu hình và nhãn judge (`scripts/make_human_check.py`); báo tỉ lệ đồng ý và kappa người–judge | Tạo lại sheet **sau khi** chấm judge xong mọi cấu hình cuối (để mẫu phủ CLAIMS test và GĐ3), rồi giao Nhật |
| Judge thấy tên cấu hình hoặc thứ tự | Lô trộn ngẫu nhiên, id 1..n, không lộ cấu hình (`docs/judge.md`) | Đã có |
| Báo chọn lọc | Bảng đủ mọi cấu hình đã chạy, kể cả cấu hình thua (Full, Full-10, Full-q); kiểm định McNemar có Holm cho các cặp chính đã định trước | Áp dụng cho bảng cuối |
| Greedy vLLM không tái lập tuyệt đối | Cache là bản gốc; báo điều này trong báo cáo | Đã ghi ở experiment_plan |
| Liên kết bằng keyword trùng cách dựng tập multi-hop | Báo riêng theo `link_type`, và báo kết quả B2+hop trên val/test (không dựng bằng keyword) | Theo dõi khi có kết quả |

## 5. Việc cần làm

| Mã | Việc | File | Cần GPU | Kiểm tra |
|---|---|---|---|---|
| T0 | Đẩy lượt CLAIMS gốc test 400 (A1, A2, Full, H, Full-q; R(H) tính sau) | `notebooks/04_claims.ipynb`, `SPLIT="test"`, `VARIANTS=["T"]`, `TOPS=[5]`, `LIMIT=None` | Có (khoảng 3–4 giờ) | Như multi-hop: đủ câu, cùng đoạn với B2, không rỗng/CJK |
| T1 | `scripts/analyze_loss.py`: độ phủ theo bước (1.3), theo tầng (1.4), ĐÚNG theo độ phủ (1.5), cầu nối (1.6); cho val, test, multi-hop | mới, kèm test hàm độ phủ | Không | Ra đúng số ở mục 1 |
| T2 | `src/hop.py`: chỉ mục keyword, liên kết thực thể, xếp bài, chọn đoạn (reranker truyền vào như hàm) | mới, kèm test trên dữ liệu giả | Không | Test: loại keyword trong câu hỏi, loại bài đã có, thứ tự xếp |
| T3 | `data/multihop_split.json` + đo recall@N đoạn ẩn trên dev 60 cho lưới (M, N, Q) | script nhỏ trong `scripts/run_hop.py --eval-retrieval` | Reranker: Kaggle (máy local thiếu RAM) | Chọn (M, N, Q) |
| T4 | `scripts/run_hop.py`: ghi `outputs/hop/hop_<split>.jsonl` (question_idx, doc ứng viên, chunk_ids bước nhảy, logit) | mới | Reranker | Đủ câu; không trùng đoạn B2 |
| T5 | Cấu hình B2+hop, B2+S, B2+hop+S trong `src/baselines.py::select_passages` (đọc file hop và file đồ thị Full); `run_baseline.py` sinh câu trả lời | sửa | vLLM | Test chặn độ dài: không bao giờ bỏ đoạn B2 |
| T6 | Notebook `notebooks/06_hop.ipynb` (sinh từ generator như 04/05): reranker bước nhảy + trả lời, chia 2 GPU | mới | Có | Chạy thử 20 câu trước |
| T7 | Judge dev → chọn → chốt (4.2) → chạy eval → judge eval | `scripts/run_judge.py` | Không | – |
| T8 | `scripts/analyze_gd3.py` (hoặc mở rộng `analyze_multihop.py`): bảng tập đánh giá, phép so chính có Holm, khám phá; tập sạch cho test | sửa/mới | Không | – |
| T9 | Phân tích định tính: 3–5 ví dụ (mhf_009; câu B2+hop sửa đúng; câu bước nhảy kéo sai) | `docs/giai_doan_3/vi_du.md` | Không | – (xong 18/12, GĐ4 R4) |

Phụ thuộc: T5/T6 cho test cần claim S1 của test, có từ T0. Dev (val, multi-hop) đã có claim.

**Trạng thái 18/12 tối:** T0–T8 xong. T0: Kaggle 04 v13, judge, `scripts/analyze_test.py`. T1: `scripts/analyze_loss.py`. T2–T4: `src/hop.py`, `scripts/run_hop.py` (`--shard`), notebook 06 (v1 val + multi-hop, v2 test). T3 tính ở local từ file điểm của 06, không cần cờ `--eval-retrieval`. T5–T6: cấu hình trong `src/baselines.py`, câu trả lời sinh bằng notebook 07 (06 chỉ chấm reranker). T7: chốt ở `experiment_plan.md` (commit `589c06c`) trước eval, eval chạy một lần (07 v5). T8: `scripts/analyze_test.py` phần 2 thay cho `analyze_gd3.py`; thêm `scripts/analyze_hop_eval.py` (kiểm tra phụ), `scripts/run_metrics.py` + notebook 08 (BERTScore). **Còn lại:** T9 (ví dụ định tính), chấm tay mù kiểm judge (`scripts/make_human_check.py`, tạo lại sheet rồi giao Nhật), viết báo cáo.

## 6. Lịch

| Ngày | Việc | Xong khi |
|---|---|---|
| 18/12 | T0 đẩy Kaggle; T1, T2; tạo `multihop_split.json` | Kernel test chạy; test T2 qua |
| 19/12 | T3 (chọn M, N, Q), T4, T5, T6 trên dev; judge dev | Có tỉ lệ ĐÚNG dev cho B2+hop, B2+S, B2+hop+S |
| 20/12 | Chọn cấu hình, **chốt (4.2)** và commit; tải output test của T0, judge CLAIMS gốc test (bắt đầu) | Mục chốt có trong `experiment_plan.md` |
| 21/12 | Chạy Ours trên test 400 + multi-hop eval 120 (một lần); judge | Đủ output |
| 22/12 | Judge phần còn lại (2 key), T8 | Đủ bảng |
| 23–27/12 | T9, hình (độ phủ theo tầng), Full-qf nếu còn quota | Đủ bảng và ví dụ cho báo cáo |

Trễ thì cắt theo thứ tự: **Full-qf → B2+hop+S → cổng g**. Không cắt: T0 (bảng chính), B2+hop (cải tiến chính), T1 (RQ3).

## 7. Ngân sách

**GPU (Kaggle, 2 × T4):**
- T0 test 400: khoảng 3–4 giờ (1.933 đoạn, gần 4 lần val; đo trên multi-hop: 2 giờ 45 phút cho 858 đoạn và 6 cấu hình kể cả baseline).
- Bước nhảy: reranker trên khoảng 10–30 đoạn/câu × (100 + 60 dev; 400 + 120 eval), dưới 30 phút; trả lời mỗi cấu hình khoảng 5–10 phút.

**Judge (Gemini 3.5 Flash-Lite, 500 lượt/ngày/project, lô 10 câu, 2 key):**

| Việc | Câu trả lời | Lượt gọi |
|---|---|---|
| CLAIMS gốc test 400: A1, A2, Full, H, Full-q | 2.000 | khoảng 200 (+ gọi lại do 503) |
| Dev: 3 cấu hình × (100 + 60) | 480 | khoảng 50 |
| Eval: 1–2 cấu hình × (400 + 120) | 520–1.040 | khoảng 55–105 |
| **Tổng** | khoảng 3.000–3.500 | **khoảng 300–360**, tức khoảng 1 ngày của 2 key |

## 8. Rủi ro

| Rủi ro | Dấu hiệu | Cách xử lý |
|---|---|---|
| Liên kết keyword "hợp" với cách dựng tập multi-hop (cặp bài được ghép vì bài này nhắc tên bài kia) | B2+hop rất cao trên multi-hop, không đổi trên test | Nêu trong Limitations; báo thêm biến thể chỉ khớp tên nút đồ thị (không quét keyword trên văn bản, 1.6: 69/180) như kiểm tra độ bền |
| Bước nhảy làm nhiễu câu một bước | B2+hop < B2 trên val | Cổng g chọn trên val; nếu vẫn kém thì Ours trên test là B2+S, B2+hop chỉ báo cho multi-hop |
| Dev 60 câu nhỏ, chọn tham số theo nhiễu | Các ô của lưới chênh nhau < 5 điểm | Chọn theo recall đoạn ẩn (ít nhiễu hơn judge), lưới nhỏ đặt trước |
| vLLM không tất định theo lô | Câu trả lời đổi giữa các lượt (đã thấy: Full 0/20 câu trùng giữa lượt 20 và 180 câu) | Mọi so sánh dùng output của cùng một lượt chạy; ghi trong Limitations |
| Judge 503 kéo dài, hết quota | Log nhiều 503 | Chia 2 key, chạy sớm trong ngày; `--max-calls` |
| Máy local thiếu RAM, ổ C đầy | Tác vụ nền bị dừng; ổ C < 2 GB | Tải output Kaggle thẳng vào ổ D (`outputs/`), không dùng scratchpad cho file lớn |

## 9. Khung báo cáo dùng kết quả giai đoạn này

- **Bảng 1:** test 400 (đủ và sạch): B0, B2, A1, A2, Full, H, R(H), B\*, **Ours**.
- **Bảng 2:** multi-hop eval 120: B2, B2-10, Full, H, Fullg, B2g, B\*, **Ours** (kèm cột 180 câu cho cấu hình gốc).
- **Bảng 3 / Hình 1 (RQ3):** độ phủ theo bước (1.3) và theo tầng (1.4).
- **Định tính:** mhf_009 (mất ở tóm tắt gốc), một câu B2+hop sửa đúng, một câu bước nhảy kéo sai.
- **Thông điệp:** trên dữ liệu y khoa tiếng Việt với ngữ cảnh ngắn, CLAIMS gốc mất thông tin ở bước chọn và tóm tắt (đo được); đồ thị của nó lại chứa đúng cầu nối mà truy xuất bỏ lỡ; dùng cầu nối cho bước truy xuất thứ hai tấn công vào nút thắt thật.

> **Sửa 18/12 (GĐ4; giữ các dòng cũ ở trên để lưu lịch sử).** Khung báo cáo thay bằng `docs/giai_doan_4/README.md` mục 4 và 7.3:
> - **Thông điệp** bỏ vế "đồ thị của nó lại chứa đúng cầu nối": cầu nối có trong cả claim lẫn đoạn gốc (mục 2, ghi chú sửa). Thông điệp mới: trong thiết lập ngữ cảnh ngắn, bằng chứng nằm gọn trong đoạn, đồ thị cục bộ + tóm tắt nhiều tầng không cải thiện QA y khoa tiếng Việt; giá trị nằm ở việc lấy thêm bằng chứng còn thiếu xuyên tài liệu, và bước này không cần đồ thị.
> - **Thêm** ablation P-hop ở mức truy xuất (bảng GĐ4 2.1), ghi rõ là phân tích sau khóa.
> - **Thêm** bảng ngân sách ngữ cảnh hẹp (GĐ4 5.1) vào Appendix, một câu kèm số ở phần phân tích chính (`python -m scripts.analyze_loss --budget`).
> - **Định tính** thêm một ví dụ dev "chỉ đoạn gốc tìm ra cầu nối" (GĐ4 Q6).

## 10. Giao nộp khi xong giai đoạn 3

1. Output và nhãn judge: CLAIMS gốc test 400; Ours trên dev và eval; ghi trong `vi_tri_output.md`.
2. Mục chốt (4.2) trong `experiment_plan.md`, có commit hash, ghi **trước** lượt eval.
3. `scripts/analyze_loss.py`, `src/hop.py`, `scripts/run_hop.py`, `scripts/analyze_gd3.py`, kèm test.
4. Bảng 1–3, hình độ phủ theo tầng, 3–5 ví dụ định tính.
