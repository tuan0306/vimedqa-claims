# Phân công

Thành viên: **Tuấn** (trưởng nhóm), **Phong**, **Nật**, **Điền**.

- **Tuấn**: phần lõi kỹ thuật (vLLM, truy xuất, CLAIMS, baseline), phân tích kết quả, và **rà soát, duyệt cuối mọi phần**.
- **Phong**: chuẩn bị dữ liệu và code đánh giá (các module có đặc tả rõ, có test), cùng chấm tay.
- **Điền**: phần viết: slide seminar, các phần báo cáo không phụ thuộc kết quả, trích dẫn, hình minh họa, LaTeX.
- **Nật**: kiểm tra dữ liệu và chấm tay.

## Quy tắc chung
Các bước cụ thể (git, Pull Request, Drive, Kaggle, chấm tay): xem `quy_trinh.md`.
- **Code:** mỗi việc làm trên một nhánh riêng, mở Pull Request trên GitHub. **Chỉ Tuấn được merge** vào `main`. PR phải có test, và test phải chạy qua.
- **Tài liệu và slide:** gửi bản nháp cho Tuấn duyệt. Bản cuối do Tuấn chốt.
- Nộp đúng định dạng và đúng hạn. Chưa chắc thì hỏi trước khi làm, đừng đoán.
- Việc chấm tay theo cặp phải **chấm độc lập**: không bàn với nhau, không xem kết quả của người kia trước khi nộp.
- Mọi file chấm tay dùng Google Sheets theo mẫu Tuấn gửi. Không đổi tên cột.

---

## Tuấn

| Thời gian | Việc |
|---|---|
| 06/12 – 08/12 | Bước 0 (repo, venv), **bước 1 (chạy thử vLLM trên Kaggle)** |
| 08/12 – 13/12 | Bước 3 (truy xuất), bước 4 (`llm.py` + cache), bước 5 (baseline), LLM-judge trong bước 6, bước 7 |
| 06/12 – 13/12 | Gửi file mẫu và hướng dẫn chấm cho từng việc chấm tay, **trước ngày bắt đầu** của việc đó |
| 12/12 – 14/12 | Script sinh khoảng 200 câu multi-hop thô (bước 8) |
| 11/12 – 21/12 | GĐ2: cài CLAIMS (A1, A2, Full) |
| 14/12 – 23/12 | Chạy toàn bộ cấu hình |
| 22/12 – 30/12 | Phân tích, viết phần Method / Experiments / Results. **Duyệt mọi PR và bản nháp** |

---

## Phong

| # | Thời gian | Việc | Giao | Đạt khi |
|---|---|---|---|---|
| P1 | 06/12 – 09/12 | **Bước 2: `src/data.py`** theo đặc tả trong `plan_giai_doan_1.md`: tải ViMedAQA, lấy mẫu test 400 / val 100 (seed 42, phân tầng, mỗi bài tối đa 1 câu), parse kho bằng `ast.literal_eval`, chuẩn hóa NFC, chia đoạn | PR gồm `src/data.py`, `scripts/prepare_data.py`, test trong `tests/`; các file `data/*.jsonl` | Test qua: chia đoạn không mất chữ, ID không trùng, cùng seed ra cùng mẫu. Tuấn duyệt PR |
| P2 | 09/12 – 10/12 | Bảng thống kê dữ liệu cho báo cáo: số bài, số đoạn, độ dài, phân bố theo chủ đề; % context gốc tìm thấy trong kho | Bảng Markdown + script sinh ra bảng đó | Số liệu sinh lại được bằng script |
| P3 | 10/12 – 13/12 | **Bước 6, phần độ đo tự động: `src/evaluate.py`**: ROUGE-L với tokenizer tiếng Việt, BERTScore, Recall@k / MRR, bootstrap CI 95%, McNemar, Cohen's kappa. **Không gồm LLM-judge** (Tuấn làm) | PR gồm `src/evaluate.py` + test | Có test cho câu tiếng Việt có dấu (ROUGE không về 0); test kappa và McNemar trên ví dụ tính tay. Tuấn duyệt PR |
| P4 | 12/12 – 13/12 | Chấm tay 20 câu trả lời baseline (cặp với Nật), để chọn model chấm | Sheet: `question_idx`, nhãn ĐÚNG / MỘT PHẦN / SAI, lý do 1 câu | Đủ 20 nhãn, có lý do cho mọi nhãn khác ĐÚNG |
| P5 | 15/12 – 19/12 | Kiểm tra khoảng 200 câu multi-hop thô (cặp với Nật) theo 3 tiêu chí trong hướng dẫn | Sheet: ID, đạt/loại theo từng tiêu chí, lý do loại | Đủ mọi dòng, mọi câu loại có lý do |
| P6 | 22/12 – 24/12 | Chấm tay 50 câu trả lời cuối (cặp với Nật) | Sheet như P4 | Đủ 50 nhãn |

## Điền

| # | Thời gian | Việc | Giao | Đạt khi |
|---|---|---|---|---|
| Đ1 | 07/12 – 10/12 | Tra license và bài báo gốc của ViMedAQA và ViMedAQA-database | Ghi chú + BibTeX | Có link nguồn chính thức |
| Đ2 | 07/12 – 12/12 | `references.bib` cho mọi tài nguyên: CLAIMS, ViMedAQA, Qwen2.5, bge-m3, bge-reranker-v2-m3, vLLM, BM25, RRF, HyDE, ROUGE, BERTScore, Cohen's kappa, và các bài trong phần Related Work | `references.bib` | Mỗi mục lấy từ nguồn chính thức (ACL Anthology, arXiv, trang model), không tự gõ tay |
| Đ3 | 08/12 – 14/12 | **Vẽ hình:** (1) sơ đồ pipeline CLAIMS của nhóm; (2) ví dụ minh họa bài toán (một câu hỏi, các đoạn truy xuất, đồ thị nhỏ, câu trả lời) | File hình (PNG/PDF) + file nguồn (draw.io) | Đúng pipeline trong `experiment_plan.md`; Tuấn duyệt |
| Đ4 | Theo ngày seminar | **Slide seminar** (≤ 20 slide) theo dàn ý trong `LM-code_requirements.md`, phần II | File slide | Đủ các mục bắt buộc; mỗi slide có hình hoặc bảng; Tuấn duyệt |
| Đ5 | 14/12 – 20/12 | **Bản nháp báo cáo, các phần không phụ thuộc kết quả**: Introduction, Problem Description (phát biểu, phạm vi, đầu vào/đầu ra, ví dụ, hình), Related Work, Data (dùng bảng của Phong) | Các phần trong template LaTeX ACL | Đúng yêu cầu ở `LM-code_requirements.md`; mọi `\cite` có trong `references.bib`; Tuấn duyệt |
| Đ6 | 14/12 – 23/12 | Chạy hộ notebook Kaggle bằng quota của mình khi Tuấn gửi: **không sửa code**, chỉ chạy và tải output | Output + ảnh chụp log cuối | Output đủ file, log không lỗi |
| Đ7 | 22/12 – 25/12 | Chấm 30 đồ thị CLAIMS (cặp với Nật) | Sheet theo mẫu | Đủ 30 đồ thị |
| Đ8 | 26/12 – 29/12 | Ghép báo cáo: dán bảng kết quả, đánh số hình/bảng, kiểm tra giới hạn trang | File `.tex` biên dịch được | Biên dịch không lỗi |

## Nật

| # | Thời gian | Việc | Giao | Đạt khi |
|---|---|---|---|---|
| N1 | 09/12 – 11/12 | Đọc 20 câu val + 20 câu test, ghi lỗi dữ liệu (câu hỏi khó hiểu, đáp án sai so với context, context lệch câu hỏi); kiểm tra chéo số đếm theo chủ đề trong file của Phong | Sheet: `question_idx`, có lỗi, loại lỗi, ghi chú + số đếm | Đủ 40 dòng; số đếm khớp |
| N2 | 12/12 – 13/12 | Chấm tay 20 câu (cặp với Phong), như P4 | Như P4 | Như P4 |
| N3 | 15/12 – 19/12 | Kiểm tra khoảng 200 câu multi-hop (cặp với Phong), như P5 | Như P5 | Như P5 |
| N4 | 22/12 – 24/12 | Chấm tay 50 câu trả lời cuối (cặp với Phong), như P6 | Như P6 | Như P6 |
| N5 | 22/12 – 25/12 | Chấm 30 đồ thị CLAIMS (cặp với Điền) | Như Đ7 | Như Đ7 |

---

## Tuấn rà soát thế nào

- **Code (P1, P3):** duyệt qua PR. Chạy test; đọc phần logic chính (lấy mẫu, chia đoạn, tokenizer ROUGE). Không merge nếu thiếu test.
- **Chấm tay theo cặp:** tính Cohen's kappa. Kappa dưới khoảng 0,6 thì xem lại những dòng hai người lệch nhau.
- **Viết và hình (Đ3–Đ5, Đ8):** đối chiếu với `experiment_plan.md` và yêu cầu giảng viên; sửa trực tiếp trên bản nháp.
- **Trích dẫn (Đ1, Đ2):** mở link nguồn của vài mục ngẫu nhiên.
- **Chạy hộ (Đ6):** so số dòng output với số câu đầu vào.
