# Kế hoạch thực nghiệm

Cập nhật file này khi kế hoạch thay đổi, ví dụ sau khi chạy thử.

Hướng chính là **tiếng Việt, miền y khoa**, để được cộng điểm. Tài nguyên: GPU miễn phí của Kaggle/Colab.

**Câu chuyện chính của báo cáo** (chốt 08/12): trả lời câu hỏi **"CLAIMS giúp khi nào?"**, không đặt mục tiêu "CLAIMS tốt hơn". Lý do: đoạn văn gốc của 85% câu test ViMedAQA nằm trọn trong một đoạn của kho (đo 08/12), tức phần lớn là câu hỏi một bước, trong khi thế mạnh của CLAIMS là gom thông tin từ nhiều nguồn. Kết quả nào cũng viết được: so câu một bước (ViMedAQA) với câu nhiều bước (tập multi-hop), và H có khắc phục được việc mất chi tiết khi tóm tắt hay không. Introduction và Conclusion viết theo khung này ngay từ đầu.

**Dữ liệu**
- Câu hỏi: `tmnam20/ViMedAQA` (HF). Test: lấy mẫu 400 câu, phân tầng 100 câu/chủ đề (body-part, disease, drug, medicine), seed cố định. Validation: 100 câu để chỉnh prompt và ngưỡng.
- Kho truy xuất: `tmnam20/ViMedAQA-database` (2.665 bài youmed.vn). Chia đoạn, index BM25 + `bge-m3`.
- Tự xây thêm khoảng 100 câu multi-hop: ghép cặp bài liên quan, LLM sinh câu hỏi cần cả hai bài, nhóm kiểm tra tay. Lý do: mỗi câu ViMedAQA chỉ cần một đoạn, không kiểm được thế mạnh xuyên tài liệu của CLAIMS.
  - **Tránh vòng tròn:** model sinh câu hỏi **phải khác họ** với Qwen (model trả lời). Kiểm tra tay là **bắt buộc**: mỗi câu 2 người, chỉ giữ câu cả hai cùng đạt. Ghi tỉ lệ loại và độ đồng thuận (Cohen's kappa) vào báo cáo.
- **Bỏ PubMedQA** (chốt 08/12): báo cáo chỉ 4 trang, ViMedAQA + multi-hop đã đủ bảng; PubMedQA là tiếng Anh nên không góp vào điểm cộng. Số liệu của bài báo chỉ trích dẫn.
- Chưa xong: kiểm tra license của ViMedAQA và trích dẫn đúng bài báo gốc của nó.

**Model và hạ tầng**
- LLM: Qwen2.5-7B-Instruct AWQ, chạy vLLM, giải mã greedy. Kaggle chạy batch chính, Colab để debug.
- Embedding / reranker: `bge-m3` + `bge-reranker-v2-m3`.
- Bắt buộc: batch lời gọi LLM theo từng bước của pipeline (không chạy tuần tự từng câu); cache mọi output LLM ra đĩa để các cấu hình dùng lại claim đã tách.
- Chạy thử 20 câu trước để đo tốc độ thật, rồi mới chạy toàn bộ.

**Cấu hình so sánh**
- B0: không RAG. B1: RAG top-k. B2: RAG + rerank.
- A1: chỉ claim (không dựng đồ thị). A2: có đồ thị, tóm tắt phẳng (không theo tầng). Full: CLAIMS đầy đủ.
- Không cài lại RAPTOR/KGP/MedRAG; chỉ trích dẫn số liệu của bài báo.
- **So sánh công bằng ở khâu truy xuất:** B2, A1, A2 và Full dùng **cùng một tập đoạn** cho mỗi câu hỏi (cùng query, cùng top-k sau rerank, lưu ra file và dùng lại). Các cấu hình chỉ khác nhau ở cách biến các đoạn đó thành ngữ cảnh. Nhờ vậy, chênh lệch giữa B2 và Full là do đồ thị và tóm tắt, không phải do truy xuất.
- Viết lại câu hỏi + HyDE (bài báo dùng cho CLAIMS) là **ablation riêng**, áp cho cả B2 và Full (B2+HyDE, Full+HyDE). Tùy chọn, làm nếu còn quota.

**Đề xuất cải tiến của nhóm** (viết vào mục 8 của báo cáo, kèm kết quả thật, kể cả khi không cải thiện)

| Mã | Đề xuất | Vấn đề nó giải quyết | So với | Chi phí thêm |
|---|---|---|---|---|
| **H** (Full+Hybrid) | Ngữ cảnh trả lời = tóm tắt theo tầng của CLAIMS **+ đoạn top-1 sau rerank** (lấy từ file truy xuất dùng chung) | Tóm tắt có thể làm mất chi tiết chính xác (liều lượng, tên thuốc); câu ViMedAQA thường chỉ cần một đoạn | Full và B2 | Chỉ sinh lại câu trả lời cuối (khoảng 100 token/câu) |
| **T** (neo tiêu đề) | Prompt tách claim nhận thêm `heading` + `keyword` của bài; mỗi claim **bắt buộc nêu thực thể chính** | Claim thiếu thực thể chính tạo nút chung chung ("bác sĩ", "tế bào") nối nhầm các bài (thấy ở lần chạy thử 06/12) | Tách claim không có tiêu đề (prompt kiểu bài báo, đã dịch sang tiếng Việt) | Tách claim thêm một lần trên val (khoảng 20–30 phút GPU) |

- **T là mặc định** cho Full, A1, A2 nếu thắng ở mốc 15/12; cấu hình "không tiêu đề" giữ lại làm ablation chỉ trên val.
- **Đo T bằng 2 thứ:** (1) chấm tay chất lượng claim trên cùng khoảng 20 đoạn (tỉ lệ claim thiếu thực thể chính, tỉ lệ claim sai so với đoạn gốc); (2) điểm câu trả lời của Full trên val 100. Kỳ vọng chắc chắn hơn ở (1); (2) có thể chênh không đáng kể.
- **Đo H** trên test 400 và tập multi-hop, cùng bootstrap CI + McNemar như các cấu hình khác. Nếu H chỉ ngang B2 thì kết luận đúng là "đồ thị không giúp thêm trên câu đơn bài"; so sánh trên tập multi-hop mới là chỗ thấy giá trị của đồ thị.
- Không viết "tốt hơn" khi chênh lệch không có ý nghĩa thống kê.
- Ý chưa làm (chỉ làm nếu dư thời gian sau 21/12): tách claim và triple trong một lần gọi để giảm khoảng 70 lời gọi tách triple mỗi câu (bước tốn thời gian nhất theo Table 7 của bài báo).

**Đánh giá**
- ROUGE-L, BERTScore đa ngôn ngữ, LLM-as-a-judge (đúng/sai so với đáp án mẫu); kiểm tra tay khoảng 50 câu để đo độ đồng thuận với LLM chấm.
- Model chấm **khác họ** với Qwen (model trả lời) để tránh tự chấm bài mình. Chọn cụ thể ở bước 6 của giai đoạn 1.
- Recall@k của truy xuất: **số chính ở mức bài** (`article_url` gốc). Đây là cận dưới: bài khác cùng chủ đề cũng có thể chứa câu trả lời (thấy ở các câu BM25 trượt trên val). Mức đoạn (Hit@k) là số phụ; "đoạn đúng" là đoạn chứa trọn context gốc, hoặc chứa 60 ký tự đầu/cuối của context khi context vắt qua hai đoạn (khoảng 15% câu). Nhờ vậy cả 500/500 câu đều có đoạn đúng, không còn trần 85% (`src/retrieval.py::gold_chunk_ids`).
- Bootstrap CI và McNemar khi so cặp cấu hình. Đánh giá tay 30–50 đồ thị (claim có đúng không, có thiếu thực thể chính không).

**Cài đặt**
- Code gốc không truy cập được, nên tự cài lại bằng Python. Lấy prompt từ phụ lục A của bài báo: Prompt 1 (tách claim), Prompt 2 (tách bổ sung), Prompt 3 (HyDE), Prompt 4 (claim of interest), Prompt 5 (tóm tắt theo tầng), Prompt 6 (tách triple), Prompt 7 (sinh câu trả lời).
- Cần sửa prompt cho dữ liệu này: Prompt 1 viết cho bài báo nghiên cứu (thời gian, cỡ mẫu, p-value), phải đổi sang bài sức khỏe phổ thông tiếng Việt. Prompt 3 và Prompt 7 viết cho câu trắc nghiệm, phải đổi sang câu hỏi mở.
- Chi tiết cần làm đúng: gộp thực thể trùng bằng clustering UPGMA (ngưỡng cosine 0.8, thực thể có hơn 50% ký tự là số thì không gộp); cạnh vô hướng, cho phép nhiều cạnh giữa hai nút; lấy top-10 claim, loại claim là láng giềng 1-hop của claim xếp hạng cao hơn; nén bằng KMeans khi ngữ cảnh vượt 2k token; khi tách triple lỗi thì thử lại → tách 2 thực thể → spaCy.
- Bài báo chạy tuần tự mất trung bình 285 giây/câu (Table 8); 400 câu sẽ mất khoảng 32 giờ. Vì vậy bắt buộc batch lời gọi của nhiều câu hỏi cùng lúc bằng vLLM.

**Lịch tổng** (nhóm 4 người, hạn nộp 31/12/2026)

| Thời gian | Giai đoạn | Xong khi |
|---|---|---|
| 06/12 – 13/12 | GĐ1: hạ tầng, dữ liệu, truy xuất, B0/B1/B2 (`plan_giai_doan_1.md`) | Có bảng B0/B1/B2 trên val, số token/giây thật |
| 09/12 – 20/12 | Tập multi-hop (song song) | Khoảng 100 câu đã qua kiểm tra tay |
| 11/12 – 21/12 | GĐ2: cài CLAIMS (A1, A2, Full), chỉnh trên val | Full chạy được trên val 100 |
| 14/12 – 23/12 | Chạy toàn bộ trên test 400 + multi-hop | Đủ output mọi cấu hình |
| 22/12 – 27/12 | GĐ3: đánh giá, chấm tay, phân tích lỗi | Đủ bảng và ví dụ cho báo cáo |
| 24/12 – 30/12 | Viết báo cáo (template ACL), đóng gói code, dữ liệu lên Google Drive | Bản báo cáo hoàn chỉnh |
| 31/12 | Dự phòng, nộp | |

- **Seminar:** chưa biết ngày, chèn vào khi có. Slide làm từ `docs/` + kết quả GĐ1.
- **Quota GPU:** mỗi thành viên có quota Kaggle riêng. Chia các lần chạy cho nhiều tài khoản (ví dụ mỗi người chạy một vài cấu hình). Để kết quả giống nhau giữa các tài khoản: ghim cùng phiên bản vLLM và model, chia sẻ cache và file đoạn đã truy xuất qua một Kaggle Dataset chung.
- Lịch dồn khá sát. Nếu 13/12 chưa xong GĐ1 thì cắt trước: ablation HyDE, rồi A2.

**Số đo tốc độ** (bước 1, chạy thử trên Kaggle ngày 06/12/2026, notebook `notebooks/00_smoke_test.ipynb`)

| Chỉ số | Giá trị |
|---|---|
| Môi trường | Kaggle, 2× Tesla T4, Python 3.13, vLLM 0.34.0, torch 2.14.0+cu130 |
| `bge-m3` | 79 đoạn/giây, 1,5 GB VRAM (toàn kho 29.322 đoạn mất khoảng 6 phút) |
| Qwen2.5-7B-Instruct-AWQ: nạp model | 85 giây |
| Sinh, batch 64 prompt | **358 token/giây** (một GPU) |
| Sinh, từng prompt | 39 token/giây (batch nhanh gấp khoảng 9 lần) |
| Tách claim (đoạn 1.200 ký tự, 456 token vào) | 334 token ra, 14,5 claim mỗi đoạn; 1/64 output bị cắt ở 512 token |

- **Lưu ý cài đặt:** phải cài kèm `nvidia-cutlass-dsl==4.8.0`, và kernel phải nạp lại `.pth` (hoặc restart) thì vLLM 0.34.0 mới chạy được. Notebook đã xử lý việc này.
- **Ước tính:** CLAIMS khoảng 12k token ra mỗi câu, tức khoảng 33 giây/câu trên một T4. 600 câu mất khoảng 5,5 giờ (khoảng 3 giờ nếu dùng cả 2 GPU, mỗi GPU một tiến trình). Cả đồ án ước khoảng 15–25 giờ GPU, nằm trong quota.

**Chất lượng tách claim** (đọc 3 output, prompt sơ sài chưa có ví dụ)
- Tách nguyên tử tốt (ví dụ mỗi tác dụng phụ một claim, có tên thuốc).
- **Lỗi chính: claim chưa độc lập ngữ cảnh** ("Mẫu tế bào được gửi đến phòng thí nghiệm", "Thận trọng khi dùng thuốc cho…" không có tên thuốc). Sẽ tạo nút chung chung nối nhầm các bài.
- Chuyển sang tiếng Anh: 1/64 output.
- Nghi bịa hoặc dịch sai nội dung (1 claim về u insulin), chưa đối chiếu với đoạn gốc.
- **Sửa ở giai đoạn 2:** đưa tiêu đề bài vào prompt và bắt buộc nêu thực thể chính; thêm ví dụ tốt và xấu bằng tiếng Việt (như Prompt 1 của bài báo); phát hiện output không phải tiếng Việt thì gọi lại; `max_tokens` khoảng 768.

**Mốc quyết định**
- **08/12 (đã chốt 06/12):** tiếp tục. Giữ Qwen2.5-7B-Instruct-AWQ, giữ 400 câu test, dùng cả 2 GPU.
- **15/12:** sau khi sửa prompt, thử CLAIMS trên khoảng 20 câu val. **Đồng thời so T và không-T** (chấm tay claim trên khoảng 20 đoạn) và **chạy thử H** trên val: chọn T hay không-T làm mặc định; H luôn được giữ làm một cấu hình vì gần như không tốn thêm. Nếu claim vẫn kém (chấm tay) hoặc CLAIMS thua B2 rõ rệt thì cắt A2 và HyDE, dồn thời gian vào prompt tách claim và tập multi-hop; chỉ đo thêm model khác nếu lỗi ngôn ngữ hoặc lỗi bịa vẫn còn nhiều.
