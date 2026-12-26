# Kế hoạch thực nghiệm

Cập nhật file này khi kế hoạch thay đổi, ví dụ sau khi chạy thử.

Hướng chính là **tiếng Việt, miền y khoa**, để được cộng điểm. Tài nguyên: GPU miễn phí của Kaggle/Colab.

**Câu chuyện chính của báo cáo** (chốt 08/12): trả lời câu hỏi **"CLAIMS giúp khi nào?"**, không đặt mục tiêu "CLAIMS tốt hơn". Lý do: đoạn văn gốc của 85% câu test ViMedAQA nằm trọn trong một đoạn của kho (đo 08/12), tức phần lớn là câu hỏi một bước, trong khi thế mạnh của CLAIMS là gom thông tin từ nhiều nguồn. Kết quả nào cũng viết được: so câu một bước (ViMedAQA) với câu nhiều bước (tập multi-hop), và H có khắc phục được việc mất chi tiết khi tóm tắt hay không. Introduction và Conclusion viết theo khung này ngay từ đầu.

**Ba câu hỏi nghiên cứu** (chốt 09/12). Trọng tâm là **cơ chế** của đề tài (đồ thị tri thức cục bộ + tóm tắt theo tầng), không phải truy xuất. Truy xuất đã gần bão hòa trên ViMedAQA (R@10 mức bài 98,2% trên test, xem mục "Kết quả truy xuất") nên giữ cố định làm nền chung cho mọi cấu hình.
- **RQ1. Mỗi tầng của cơ chế đóng góp gì?** Chuỗi B2 (đoạn gốc) → A1 (chỉ claim) → A2 (đồ thị, tóm tắt phẳng) → Full (tóm tắt theo tầng) → H (Full + đoạn top-1) trên test 400. Cùng 5 đoạn đầu vào nên chênh lệch chỉ do cơ chế. Dự đoán trên câu một bước: tóm tắt làm mất chi tiết, H lấy lại được.
- **RQ2. Cơ chế giúp khi nào?** (quan trọng nhất)
  - Tập multi-hop: nơi đồ thị có thể nối bằng chứng giữa các bài. **Đường găng từ 09/12.**
  - **Thiết lập oracle trên tập multi-hop:** ngữ cảnh = các đoạn bằng chứng của cả hai bài, bù đủ 5 đoạn bằng đoạn truy xuất được. Tách lỗi do truy xuất (không lấy được bài thứ hai) khỏi lỗi do cơ chế.
  - Phân tích theo số bài khác nhau trong 5 đoạn đưa vào LLM (test 400: 1 bài 127 câu, 2 bài 114, 3 bài 78, 4 bài 52, 5 bài 29; gộp thành 1 / 2 / ≥3 bài vì nhóm 5 bài chỉ 29 câu): so Full với B2 ở từng nhóm. Không tốn thêm GPU. Lưu ý khi viết: nhóm do truy xuất quyết định, không chia ngẫu nhiên, nên chỉ cho thấy tương quan, không chứng minh nhân quả.
  - **Ngữ cảnh rộng (top-10):** so B2-10 với Full-10 (xem "Cấu hình so sánh"). Đây là điều kiện gần với thiết kế của CLAIMS: ngữ cảnh vượt ngưỡng nén 2k token, nhiều đoạn nhiễu hơn.
  - Phân tích theo **số đoạn có điểm rerank > 0,5** trong top-5 (test 400: 0 đoạn 8 câu, 1 đoạn 63, 2 đoạn 65, 3 đoạn 48, 4 đoạn 36, 5 đoạn 180). Điểm có sẵn trong `retrieved_*.jsonl`, không tốn GPU, ít phụ thuộc cách cắt đoạn hơn "số bài". Gộp thành 3 nhóm (≤1, 2–4, 5) để mỗi nhóm đủ lớn.
  - Phân tích theo việc câu hỏi có nêu `keyword` của bài hay không (319/81 câu test). Câu không nêu tên khó truy xuất hơn (R@1 71,6% so với 97,5%), có thể là nơi việc nối thông tin giúp nhiều hơn. Đây là bản rẻ thay cho thí nghiệm entity masking của bài báo.
  - **Đề xuất R** (xem bảng đề xuất): biến kết quả RQ2 thành phương pháp chọn ngữ cảnh cho từng câu.
- **RQ3. Bên trong cơ chế diễn ra thế nào?**
  - Thống kê đồ thị mỗi câu: số nút, số cạnh, **số cạnh nối giữa hai bài khác nhau**, số thành phần liên thông; xem CLAIMS có thua khi đồ thị rời rạc không. So với phụ lục C của bài báo (cấu trúc đồ thị dự đoán kém, chỉ số thành phần liên thông có ý nghĩa yếu).
  - **Độ đa dạng nguồn** (như "source diversity" ở mục 4.6 của bài báo): tỉ lệ trong 5 đoạn đầu vào có claim đi vào bản tóm tắt cuối. Tính từ đồ thị, không cần LLM.
  - Chấm tay 30–50 đồ thị (claim đúng/sai, thiếu thực thể chính), đồng thời là phép đo cho T.
  - Độ nén ngữ cảnh (token tóm tắt so với 5 đoạn gốc) và chi phí GPU mỗi câu.
  - Phân tích lỗi theo chủ đề, tập trung `disease` và `body-part` (truy xuất trượt nhiều nhất).
  - **Phân loại lỗi theo tầng pipeline** (phân tích định tính chính): với mỗi câu sai trong mẫu khoảng 50 câu, truy xem lỗi bắt đầu ở đâu: (1) truy xuất trượt; (2) claim làm mất hoặc sai thông tin; (3) đồ thị thiếu liên kết cần thiết; (4) tóm tắt làm rơi chi tiết; (5) bước sinh câu trả lời bịa hoặc lạc đề; (6) LLM chấm sai; (7) lỗi dữ liệu (câu đã bị gắn cờ). Đủ file trung gian để truy vì mọi bước đều được cache.
- **Câu kết luận nhắm tới:** đồ thị cục bộ + tóm tắt theo tầng giúp khi bằng chứng rải ở nhiều tài liệu, có thể mất chi tiết khi câu trả lời nằm trong một đoạn; kết hợp tóm tắt với đoạn gốc (H) giữ được cả hai. Viết theo kết quả thật, kể cả khi không đúng dự đoán.

**Định vị so với bài báo tham khảo** (chốt 09/12). CLAIMS (ACL 2026) là điểm xuất phát, không phải đặc tả bắt buộc (`LM-code_requirements.md`, mục I.7). Nhóm giữ **lõi phương pháp** (claim nguyên tử → triple → đồ thị cục bộ → claim of interest → tóm tắt theo tầng) và đổi thiết lập để trả lời đúng những hạn chế chính bài báo nêu ở mục Limitations:
- *"Free-form reasoning … extending to free-form reasoning would require adapting our summarization approach for open-ended answer generation and developing appropriate evaluation metrics"* → nhóm đánh giá CLAIMS trên **câu hỏi mở**, kèm độ đo phù hợp (LLM-judge có kiểm chứng bằng chấm tay).
- *"We currently only test on Mistral-7B-Instruct-v0.1 … plan on testing … a more diverse set of retrieval datasets"* → model mới hơn (Qwen2.5-7B), **ngôn ngữ và kho mới** (tiếng Việt, youmed.vn).
- Bài báo chỉ báo "CLAIMS tốt hơn" trên trung bình; nhóm hỏi **khi nào** nó giúp (RQ2) và **vì sao** (RQ3). Phụ lục C của bài báo thấy cấu trúc đồ thị dự đoán đúng/sai kém, nội dung tóm tắt (điểm reranker) dự đoán tốt hơn; nhóm kiểm tra lại phát hiện này trên dữ liệu mới và dùng nó cho đề xuất R.

| Thành phần | Bài báo CLAIMS | Nhóm | Lý do |
|---|---|---|---|
| Dạng câu hỏi | Trắc nghiệm (PubMedQA, MedQA, MMLU) | Câu hỏi mở (ViMedAQA) + tập multi-hop tự xây | Điểm cộng tiếng Việt; đúng hạn chế "free-form" bài báo nêu |
| Độ đo | Accuracy, 5 lần xáo đáp án | LLM-judge (tỉ lệ đúng, tương tự accuracy) + ROUGE-L, BLEU, BERTScore (bộ độ đo của bài ViMedAQA) | Câu hỏi mở không có đáp án để xáo; giữ độ đo của bài gốc dữ liệu để so được |
| LLM | Mistral-7B-Instruct-v0.1 | Qwen2.5-7B-Instruct AWQ (vLLM, T4) | Hỗ trợ tiếng Việt; vừa GPU miễn phí |
| Kho truy xuất | 4 nguồn (Simple Wikipedia, sách MedQA, StatPearls, PubMed) | 1 kho: ViMedAQA-database (2.665 bài) | Kho đi kèm bộ câu hỏi, biết bài gốc nên đo được Recall@k |
| Truy xuất | Viết lại câu hỏi + HyDE, BM25/dense + RRF, 3 tài liệu mỗi nguồn | Chỉ câu hỏi, BM25 + bge-m3 + RRF + rerank, top-5 | HyDE cắt vì truy xuất đã bão hòa (R@10 98,2%) |
| Lượng ngữ cảnh mỗi câu | 12 tài liệu (3 × 4 nguồn, có full-text), chia đoạn tới 1.024 token; nén KMeans khi vượt 2k token | top-5: trung vị 4.481 ký tự (~1,5k token), **dưới ngưỡng nén**; thêm top-10: 8.773 ký tự (~3k token) | top-5 là cấu hình chính cho so sánh công bằng với B2; top-10 kiểm CLAIMS ở điều kiện gần thiết kế gốc |
| Tách claim | Prompt 1–2 (bài nghiên cứu tiếng Anh) | Prompt viết lại cho bài sức khỏe tiếng Việt + **T** (neo tiêu đề) | Claim thiếu thực thể chính khi chạy thử |
| Đồ thị, claim of interest, tóm tắt theo tầng | UPGMA 0,8; top-10; tóm tắt từ ngoài vào trong | **Giữ nguyên** | Lõi của đề tài |
| Ngữ cảnh trả lời | Chỉ bản tóm tắt | Thêm **H** (tóm tắt + đoạn top-1) và **R** (chọn ngữ cảnh cho từng câu) | Giữ chi tiết; dùng đồ thị khi nó có ích |
| So sánh | RAPTOR, KGP, SiReRAG, MedRAG (cài lại) | B0/B1/B2, B* (ngữ cảnh vàng), ablation A1/A2 | Không đủ quota cài lại 4 hệ; ablation trả lời đúng câu hỏi về cơ chế |
| Phân tích | Component analysis, entity masking, chấm tay 123 đồ thị | Phân tích theo nhóm câu, thống kê đồ thị, độ đa dạng nguồn, phân loại lỗi theo tầng, chấm tay 30–50 đồ thị | Entity masking cần model 70B; thay bằng tách nhóm câu có/không nêu tên chủ thể |

**Dữ liệu**
- Câu hỏi: `tmnam20/ViMedAQA` (HF). Test: lấy mẫu 400 câu, phân tầng 100 câu/chủ đề (body-part, disease, drug, medicine), seed cố định. Validation: 100 câu để chỉnh prompt và ngưỡng.
- Kho truy xuất: `tmnam20/ViMedAQA-database` (2.665 bài youmed.vn). Chia đoạn, index BM25 + `bge-m3`.
- Tự xây thêm tập multi-hop: ghép cặp bài liên quan, LLM sinh câu hỏi cần cả hai bài, nhóm kiểm tra tay. **Cỡ (sửa 09/12):** 350 cặp → khoảng 300 câu thô → mục tiêu khoảng 150 câu sạch (CI khoảng ±8 điểm, chỉ kết luận được chênh lệch từ khoảng 10 điểm). **Cặp bài xong 13/12** (P7, PR #14 và #15): 350 cặp, thuốc–bệnh 131 / bệnh–bộ phận 89 / dược liệu–bệnh 130; loại bệnh–bộ phận chỉ nhận cặp hai bài nhắc tới nhau nên không đủ 1/3, hai loại kia bù; 0 cặp lộ cầu nối; đọc 20 cặp ngẫu nhiên thấy khoảng 17 cặp liên quan thật. File: Drive `data/multihop_pairs.jsonl`. **Câu hỏi xong 13/12:** Claude Opus 5.5 sinh 169 câu đạt từ 350 cặp (bỏ 181, có lý do), Drive `data/multihop_raw.jsonl`; sau khi P5/N3 lọc có thể dưới 150 câu, CI sẽ rộng hơn ±8 điểm. **Bản cuối 14/12:** sinh lại theo quy tắc v2 và lọc rò rỉ truy xuất thay cho kiểm tra tay, còn **180 câu** (`data/multihop_final.jsonl`; bài ẩn không vào top-5 sau rerank ở câu nào, bài được nêu luôn vào), xem `docs/multihop_generation.md` mục Bản v2. P5/N3 bỏ. Lý do: mỗi câu ViMedAQA chỉ cần một đoạn, không kiểm được thế mạnh xuyên tài liệu của CLAIMS. **Đường găng từ 09/12** (RQ2). Đo truy xuất riêng cho tập này: tỉ lệ lấy được **cả hai** bài trong top-5, không dùng lại con số của ViMedAQA.
  - **Tránh vòng tròn:** model sinh câu hỏi **phải khác họ** với Qwen (model trả lời). ~~Kiểm tra tay là bắt buộc: mỗi câu 2 người.~~ **Sửa 14/12:** không kiểm tra tay; thay bằng lọc rò rỉ truy xuất và kiểm tra tự động (`docs/multihop_generation.md` mục Bản v2). Báo cáo ghi rõ là không có người kiểm tra độc lập.
- **Bỏ PubMedQA** (chốt 08/12): báo cáo chỉ 4 trang, ViMedAQA + multi-hop đã đủ bảng; PubMedQA là tiếng Anh nên không góp vào điểm cộng. Số liệu của bài báo chỉ trích dẫn.
- **ViMedAQA** (Tran et al., 2024, ACL SRW, `2024.acl-srw.31`): 44.313 câu, test 2.217, val 2.215; license **CC BY-NC 4.0** (chỉ dùng phi thương mại, phù hợp đồ án). Câu hỏi do **Gemini 1.0 sinh từ chính đoạn văn** rồi người kiểm tra; điều này giải thích vì sao câu hỏi trùng từ với bài gốc và truy xuất dễ (mục "Kết quả truy xuất"). Bài ViMedAQA đánh giá với **đoạn văn vàng** (open-book), không có bước truy xuất, nên số của họ không so trực tiếp được với B1/B2; so được với **B\***.
- **Lỗi dữ liệu (xong 13/12):** Tuấn gắn cờ 74/500 câu, Nhật (N1, chấm độc lập) 97/500, cả hai cùng gắn cờ 50, lệch 71. Đồng ý 85,8%, **Cohen's kappa 0,50** (test 0,50, val 0,50). Bản của Tuấn chỉ xét loại 3 trên 118 câu có dưới 80% âm tiết đáp án nằm trong context; bỏ 14 cờ loại 3 của Nhật nằm ngoài phạm vi đó thì kappa 0,55. **Phân xử 71 câu lệch:** dự kiến giao Điền chấm mù, nhưng thực tế Tuấn phân xử (có LLM hỗ trợ đọc) sau khi đã xem nhãn của cả hai người, nên **không phải lượt chấm mù độc lập**; báo cáo phải ghi đúng như vậy. Kết quả: 56/71 câu có lỗi (39/47 câu chỉ Nhật gắn cờ, 17/24 câu chỉ Tuấn gắn cờ). Tổng câu lỗi 106/500; **tập sạch: test 316/400, val 78/100**. Danh sách câu lỗi: Drive `data/qa_errors_final.json`; lý do từng câu lệch: Sheet "Phân xử câu lệch N1" trong `cham_tay/`. **Quy tắc chốt trước khi có kết quả chính:** tập "sạch" bỏ câu cả hai cùng gắn cờ và câu lệch mà người phân xử xác nhận có lỗi. Báo kappa trước phân xử trong báo cáo. Mọi bảng chính báo trên **hai tập**: đủ 400 câu và tập đã loại câu lỗi (theo bản thống nhất). Nếu thứ hạng các cấu hình không đổi giữa hai tập thì kết luận chắc hơn.

**Model và hạ tầng**
- LLM: Qwen2.5-7B-Instruct AWQ, chạy vLLM, giải mã greedy, **xử lý câu lẫn chữ CJK** (chữ Hán, kana, Hangul, dấu câu toàn khổ; `src/llm.py::fix_cjk`): sinh lại với prompt dặn thêm "chỉ viết tiếng Việt" và lấy 4 mẫu (temperature 0,7, seed 42), chọn mẫu đầu tiên không có CJK, không có thì cắt. Greedy + dặn thêm chỉ sửa được 3/11 câu (sau "tiền" model gần như chắc chắn viết 史). Greedy của vLLM không tái lập tuyệt đối giữa các lần chạy (22/500 câu khác dù prompt giống), nên **cache là bản gốc của kết quả**. Không cấm token trong vLLM được: `logit_bias` và `allowed_token_ids` đều làm EngineCore chết trên T4 (vLLM 0.34). Lý do: lần chạy val baseline 09/12 có 12/500 câu trả lời chuyển sang tiếng Trung giữa câu. Ghi vào báo cáo như một thay đổi về giải mã. Số ký tự/token đo thật trên prompt có ngữ cảnh: khoảng 3,25. Kaggle chạy batch chính, Colab để debug.
- Embedding / reranker: `bge-m3` + `bge-reranker-v2-m3`.
- Bắt buộc: batch lời gọi LLM theo từng bước của pipeline (không chạy tuần tự từng câu); cache mọi output LLM ra đĩa để các cấu hình dùng lại claim đã tách.
- Chạy thử 20 câu trước để đo tốc độ thật, rồi mới chạy toàn bộ.

**Cấu hình so sánh**
- B0: không RAG. B1: RAG top-k. B2: RAG + rerank. **B\***: ngữ cảnh vàng (đoạn context gốc của câu hỏi), là cận trên của bước trả lời và tương ứng thiết lập open-book không nhiễu của bài ViMedAQA. Chỉ một lời gọi mỗi câu.
- A1: chỉ claim (không dựng đồ thị). Thứ tự ưu tiên khi trễ: xem mục "Lịch tổng" (giữ A2, cắt R → A1 trước). A2: có đồ thị, tóm tắt phẳng (không theo tầng). Full: CLAIMS đầy đủ.
- **Ngữ cảnh rộng: B2-10, Full-10** (thêm 09/12). Lấy 10 đoạn đầu của `data/runs/rerank_<split>.jsonl` (đã có 20 đoạn mỗi câu, không truy xuất lại). Chạy trên val 100, multi-hop, và 200 câu test (50 câu mỗi chủ đề, seed 42). Lý do: với top-5 ngữ cảnh chỉ khoảng 1,5k token, dưới ngưỡng nén 2k của bài báo, B2 đọc hết được nên CLAIMS không có nhiễu để lọc. Top-10 dài nhất 12.488 ký tự (~4,2–4,8k token) **không vừa** `max_model_len` 4096 mặc định của `src/llm.py`, nên mọi lần chạy có top-10 dùng `max_model_len` 8192 (`scripts/run_baseline.py`; Full-10 cũng phải vậy). Top-20 (p90 ~7k token) không dùng. Thay cho ý "độ bền với đoạn nhiễu" ở dưới.
- Không cài lại RAPTOR/KGP/MedRAG; chỉ trích dẫn số liệu của bài báo.
- **So sánh công bằng ở khâu truy xuất:** B2, A1, A2 và Full dùng **cùng một tập đoạn** cho mỗi câu hỏi (cùng query, cùng top-k sau rerank, lưu ra file và dùng lại). Các cấu hình chỉ khác nhau ở cách biến các đoạn đó thành ngữ cảnh. Nhờ vậy, chênh lệch giữa B2 và Full là do đồ thị và tóm tắt, không phải do truy xuất.
- ~~Viết lại câu hỏi + HyDE làm ablation riêng.~~ **Đã cắt (09/12):** truy xuất chỉ bằng câu hỏi đã đạt R@10 98,2% trên test, HyDE gần như không còn chỗ để cải thiện. Thời gian dồn cho tập multi-hop. Nêu trong báo cáo là khác biệt so với bài báo, kèm lý do.

**Đề xuất cải tiến của nhóm** (viết vào mục 8 của báo cáo, kèm kết quả thật, kể cả khi không cải thiện)

| Mã | Đề xuất | Vấn đề nó giải quyết | So với | Chi phí thêm |
|---|---|---|---|---|
| **H** (Full+Hybrid) | Ngữ cảnh trả lời = tóm tắt theo tầng của CLAIMS **+ đoạn top-1 sau rerank** (lấy từ file truy xuất dùng chung) | Tóm tắt có thể làm mất chi tiết chính xác (liều lượng, tên thuốc); câu ViMedAQA thường chỉ cần một đoạn | Full và B2 | Chỉ sinh lại câu trả lời cuối (khoảng 100 token/câu) |
| **R** (chọn ngữ cảnh) | Với mỗi câu, chọn giữa đoạn gốc (B2) và tóm tắt CLAIMS (Full hoặc H) theo tín hiệu có sẵn. **Tín hiệu chính: nội dung** (điểm reranker của bản tóm tắt so với của đoạn top-1, theo phụ lục C của bài báo). **Ablation: tín hiệu cấu trúc** (có cạnh nối giữa hai bài hay không) và **số đoạn có điểm rerank > 0,5** (có sẵn, xem RQ2). Ngưỡng chỉnh trên val 100 nên dễ khớp nhiễu: R là thử nghiệm phụ, viết như vậy trong báo cáo | Tóm tắt giúp ở câu cần nối nhiều nguồn nhưng làm mất chi tiết ở câu một đoạn (giả thuyết RQ2) | B2, Full, H | Gần như 0: câu trả lời đã có trong cache; chỉ cần chấm reranker cho bản tóm tắt. **Chốt quy tắc và ngưỡng trên val, áp nguyên lên test** |
| **T** (neo tiêu đề) | Prompt tách claim nhận thêm `heading` + `keyword` của bài; mỗi claim **bắt buộc nêu thực thể chính** | Claim thiếu thực thể chính tạo nút chung chung ("bác sĩ", "tế bào") nối nhầm các bài (thấy ở lần chạy thử 06/12) | Tách claim không có tiêu đề (prompt kiểu bài báo, đã dịch sang tiếng Việt). **Lưu ý (13/12):** bản không-T của Đ12 dịch sát bài báo, nên khác bản T cả ở tiêu đề lẫn phần viết lại cho bài sức khỏe tiếng Việt; chênh lệch đo được là gộp hai yếu tố, phải ghi rõ hoặc thêm một bản T bỏ khối tiêu đề | Tách claim thêm một lần trên val (khoảng 20–30 phút GPU) |

- **T là mặc định** cho Full, A1, A2 nếu thắng ở mốc 17/12; cấu hình "không tiêu đề" giữ lại làm ablation chỉ trên val.
- **Đo T bằng 2 thứ:** (1) chấm tay chất lượng claim trên cùng khoảng 20 đoạn (tỉ lệ claim thiếu thực thể chính, tỉ lệ claim sai so với đoạn gốc); (2) điểm câu trả lời của Full trên val 100. Kỳ vọng chắc chắn hơn ở (1); (2) có thể chênh không đáng kể.
- **Kết quả (1), 17/12: chọn T.** Chấm 471 claim của 20 đoạn (đoạn top-1 của 20 câu val, Kaggle `vimedqa-04-claims` v3), Sheet `cham_tay/Chấm claim T vs không-T (20 đoạn, mốc 17/12)`. Claude chấm hai lần, lần 2 mù (ẩn tên bản, xáo trộn); lệch 9/471 claim, kappa 0,95, đã phân xử. Đây là độ ổn định của một người chấm, không phải độ đồng ý giữa hai người; cột cho Tuấn chấm vẫn để trống. Nhãn chốt, T so với không-T: thiếu thực thể chính 7,2% so với 19,8% (T tốt hơn ở 10 đoạn, kém hơn ở 3), claim đạt 80,7% so với 71,5%, nêu keyword 76,1% so với 56,0%, sai so với đoạn gốc ngang nhau (8,0% và 7,7%). Giá của T: mất điều kiện/cắt cụt 4,2% so với 1,0% (tách danh sách làm rơi "tại Hoa Kỳ", liều dùng), sót ý ở 9/20 đoạn so với 5/20, nhiều hơn 28% claim. Lỗi sai chung của cả hai bản: gán rủi ro của "những thuốc này" ở đoạn trước cho chủ thể của bài (hoài sơn). (2) chưa đo; nếu Full-T thua Full-không-T rõ rệt trên val 100 thì xem lại quyết định.
- **Đo R** như H. Rủi ro: nếu Full không hơn B2 ở nhóm câu nào thì R không có gì để chọn; khi đó vẫn báo, đó là bằng chứng phản bác giả thuyết RQ2.
- **Đo H** trên test 400 và tập multi-hop, cùng bootstrap CI + McNemar như các cấu hình khác. Nếu H chỉ ngang B2 thì kết luận đúng là "đồ thị không giúp thêm trên câu đơn bài"; so sánh trên tập multi-hop mới là chỗ thấy giá trị của đồ thị.
- Không viết "tốt hơn" khi chênh lệch không có ý nghĩa thống kê.
- ~~Ý chưa làm: độ bền với đoạn nhiễu (đoạn vàng + m đoạn nhiễu).~~ **Thay bằng thiết lập top-10 (09/12)**: cùng kiểm mục tiêu "lọc nhiễu" của CLAIMS nhưng dùng nhiễu thật từ truy xuất, không cần dựng dữ liệu nhân tạo.
- Ý chưa làm (chỉ làm nếu dư thời gian sau 21/12): tách claim và triple trong một lần gọi để giảm khoảng 70 lời gọi tách triple mỗi câu (bước tốn thời gian nhất theo Table 7 của bài báo).

**Đánh giá**
- **Độ đo chính: LLM-as-a-judge** (ĐÚNG / MỘT PHẦN / SAI so với đáp án mẫu; báo tỉ lệ đúng, tương tự accuracy của bài báo); kiểm tra tay khoảng 50 câu để đo độ đồng thuận với LLM chấm.
  - **Chốt trước khi chạy (09/12):** số chính = tỉ lệ ĐÚNG (MỘT PHẦN tính 0), dùng cho McNemar. Số phụ = điểm mềm (ĐÚNG 1, MỘT PHẦN 0,5, SAI 0), dùng cho bootstrap CI. Không đổi quy tắc sau khi thấy kết quả.
- **ROUGE-L/BLEU thiên vị cấu hình dùng đoạn gốc:** đáp án mẫu gần như chép từ context (bản chấm của Tuấn: 382/500 đáp án có ≥ 80% âm tiết nằm trong context), nên B2/B\* được lợi về trùng từ, còn tóm tắt của CLAIMS diễn đạt lại nên bị thiệt một cách có hệ thống. Ghi rõ trong báo cáo; kết luận chính dựa trên LLM-judge.
- **Độ đo tự động: ROUGE-L, BLEU, BERTScore**, đúng bộ độ đo bài ViMedAQA dùng (trừ METEOR: khớp đồng nghĩa và từ gốc của METEOR dựa trên WordNet tiếng Anh, không có tác dụng với tiếng Việt). Tách token theo âm tiết, chữ thường, giữ dấu.
- Model chấm **khác họ** với Qwen (model trả lời) để tránh tự chấm bài mình, và khác Claude Opus 5.5 (model sinh câu multi-hop). **Chốt 14/12: Gemini 3.5 Flash-Lite**, gói miễn phí với hạn mức 15 RPM, 250k TPM, 500 RPD (số do Tuấn cung cấp, chưa thử bằng lời gọi thật).
  - **Hạn mức chặt nhất là 500 yêu cầu/ngày.** Mọi bảng báo trên cả tập đủ lẫn tập sạch, nên phải chấm đủ val 100, test 400 và multi-hop 180. Ước tính khoảng 6.600 câu trả lời: 5 baseline (multi-hop thêm B2g), A1, A2, Full, H, cộng B2-10 và Full-10 (trên test chỉ 200 câu); R không tốn thêm vì dùng lại nhãn của câu trả lời nó chọn. Mỗi câu một lời gọi sẽ mất khoảng 13 ngày, nên **gộp nhiều câu trong một lời gọi** và trả JSON. TPM và RPM không phải giới hạn (ước tính 250 token mỗi câu, tổng khoảng 1,6 triệu token).
  - **Tiêu chí, prompt và cách vận hành: `docs/judge.md` (chốt 14/12, prompt ở `src/prompts.py`, `JUDGE_VERSION = "judge-v2"`).** Tóm tắt: đáp án mẫu là chuẩn; câu multi-hop chấm hai trường (thực thể ẩn, nội dung) rồi code tính nhãn; chấm mù cấu hình; cache theo (câu, câu trả lời, phiên bản prompt); cỡ lô chốt bằng lượt chấm tay (P4/N2). Lời gọi lỗi và thử lại cũng tính vào hạn mức ngày; trích dẫn model chấm trong báo cáo.
- Recall@k của truy xuất: **số chính ở mức bài** (`article_url` gốc). Đây là cận dưới: bài khác cùng chủ đề cũng có thể chứa câu trả lời (thấy ở các câu BM25 trượt trên val). Mức đoạn (Hit@k) là số phụ; "đoạn đúng" là đoạn chứa trọn context gốc, hoặc chứa 60 ký tự đầu/cuối của context khi context vắt qua hai đoạn (khoảng 15% câu). Nhờ vậy cả 500/500 câu đều có đoạn đúng, không còn trần 85% (`src/retrieval.py::gold_chunk_ids`).
- Bootstrap CI và McNemar khi so cặp cấu hình. Đánh giá tay 30–50 đồ thị (claim có đúng không, có thiếu thực thể chính không).
- Phân tích cho RQ2, RQ3 (theo số bài trong top-5, thống kê đồ thị, độ nén, lỗi theo chủ đề): xem mục "Ba câu hỏi nghiên cứu" ở đầu file.

**Cài đặt**
- Code gốc không truy cập được, nên tự cài lại bằng Python. **Bản nháp prompt tiếng Việt đã có** (Đ12, merge 13/12, `docs/prompts_draft.md`): Prompt 1 bản T v2.1 và bản không-T, Prompt 2, 4, 5, 6 và fallback triple; bản T v2.1 **chưa chạy thử** (số đo trong file là của v2), chạy thử khoảng 20 đoạn trước khi dùng. Lấy prompt từ phụ lục A của bài báo: Prompt 1 (tách claim), Prompt 2 (tách bổ sung), Prompt 3 (HyDE, không dùng vì đã cắt), Prompt 4 (claim of interest), Prompt 5 (tóm tắt theo tầng), Prompt 6 (tách triple), Prompt 7 (sinh câu trả lời).
- Cần sửa prompt cho dữ liệu này: Prompt 1 viết cho bài báo nghiên cứu (thời gian, cỡ mẫu, p-value), phải đổi sang bài sức khỏe phổ thông tiếng Việt. Prompt 7 viết cho câu trắc nghiệm, được thay bằng **prompt trả lời dùng chung** của baseline (bước 5): mọi cấu hình dùng cùng một prompt, chỉ khác ngữ cảnh.
- **Khử claim trùng trước khi dựng đồ thị** (khác bài báo): 194/400 câu test có 2 đoạn liền nhau cùng section trong top-5, chồng lấn 200 ký tự (`src/data.py`, `overlap=200`), nên sinh claim trùng, làm phồng đồ thị và thống kê RQ3. Gộp claim giống hệt sau chuẩn hóa (NFC, chữ thường, bỏ khoảng trắng thừa) hoặc cosine bge-m3 > 0,95; giữ danh sách đoạn nguồn của claim đã gộp (cần cho độ đa dạng nguồn).
- Chi tiết cần làm đúng: gộp thực thể trùng bằng clustering UPGMA (ngưỡng cosine 0.8, thực thể có hơn 50% ký tự là số thì không gộp); cạnh vô hướng, cho phép nhiều cạnh giữa hai nút; lấy top-10 claim, loại claim là láng giềng 1-hop của claim xếp hạng cao hơn; nén bằng KMeans khi ngữ cảnh vượt 2k token; khi tách triple lỗi thì thử lại → tách 2 thực thể → spaCy.
- Bài báo chạy tuần tự mất trung bình 285 giây/câu (Table 8); 400 câu sẽ mất khoảng 32 giờ. Vì vậy bắt buộc batch lời gọi của nhiều câu hỏi cùng lúc bằng vLLM.

**Lịch tổng** (nhóm 4 người, hạn nộp ban đầu 31/12/2026, dời sang 07/01/2027; lịch mới từ 24/12: `docs/giai_doan_6/README.md` mục 9)

| Thời gian | Giai đoạn | Xong khi |
|---|---|---|
| 06/12 – 13/12 | GĐ1: hạ tầng, dữ liệu, truy xuất, B0/B1/B2 (`plan_giai_doan_1.md`) | Có bảng B0/B1/B2 trên val, số token/giây thật |
| 09/12 – 20/12 | Tập multi-hop (song song, **đường găng**; Tuấn viết prompt, Phong chạy sinh câu) | **Xong 14/12:** 180 câu `data/multihop_final.jsonl`, qua lọc rò rỉ truy xuất (không kiểm tra tay) |
| 11/12 – 21/12 | GĐ2: cài CLAIMS (A1, A2, Full), chỉnh trên val. Plan chi tiết và chia việc (14/12): `docs/giai_doan_2/README.md` | Full chạy được trên val 100 |
| 14/12 – 23/12 | Chạy toàn bộ trên test 400 + multi-hop | Đủ output mọi cấu hình |
| 18/12 – 27/12 | GĐ3 (Tuấn): phân tích lỗi → phương pháp cải tiến CLAIMS-Hop, chọn trên dev, đánh giá một lần trên test 400 + multi-hop eval 120. Plan chi tiết (18/12): `docs/giai_doan_3/README.md` | Đủ bảng và ví dụ cho báo cáo |
| 24/12 – 31/12 trưa | GĐ6: thực nghiệm bổ sung (`docs/giai_doan_6/README.md`) | Khóa thực nghiệm, dàn ý sửa theo kết quả |
| 31/12 – 06/01/2027 | GĐ7: viết báo cáo (template ACL), đóng gói code, dữ liệu lên Google Drive (`docs/giai_doan_7/README.md`) | Bản báo cáo hoàn chỉnh |
| 07/01/2027 | Dự phòng, hạn nộp | |

- **Quota GPU:** mỗi thành viên có quota Kaggle riêng. Chia các lần chạy cho nhiều tài khoản (ví dụ mỗi người chạy một vài cấu hình). Để kết quả giống nhau giữa các tài khoản: ghim cùng phiên bản vLLM và model, chia sẻ cache và file đoạn đã truy xuất qua một Kaggle Dataset chung.
- Lịch dồn khá sát. HyDE đã cắt 09/12. Nếu trễ, cắt theo thứ tự: **R → A1 → ablation T** (giữ cấu hình T mặc định). **Không cắt A2**: A2 (tóm tắt phẳng) so với Full là ablation duy nhất kiểm phần *multi-level* trong tên đề tài.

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
- **Ước tính (sửa 09/12 theo độ dài ngữ cảnh thật):** đoạn trung vị chỉ 597 ký tự, top-5 trung vị 4.481 ký tự, nên khoảng 40–50 claim mỗi câu. CLAIMS top-5 khoảng **5–6k token ra mỗi câu** (claim ~1,3k + triple ~50 × 40 = 2k + tóm tắt ~2k), tức khoảng 15 giây/câu trên một T4; top-10 khoảng 10–12k token/câu. Tổng: top-5 cho val + test + multi-hop × 2 (khoảng 700 lượt) ≈ 4M token ≈ 3 giờ; top-10 cho khoảng 400 câu ≈ 4,5M token ≈ 3,5 giờ (chia đôi nếu dùng 2 GPU). Cả đồ án vẫn ước 15–25 giờ GPU, nằm trong quota. Số ký tự/token (~3) suy từ lần chạy thử; đo lại bằng tokenizer Qwen ở lần chạy 20 câu đầu tiên.

**Chất lượng tách claim** (đọc 3 output, prompt sơ sài chưa có ví dụ)
- Tách nguyên tử tốt (ví dụ mỗi tác dụng phụ một claim, có tên thuốc).
- **Lỗi chính: claim chưa độc lập ngữ cảnh** ("Mẫu tế bào được gửi đến phòng thí nghiệm", "Thận trọng khi dùng thuốc cho…" không có tên thuốc). Sẽ tạo nút chung chung nối nhầm các bài.
- Chuyển sang tiếng Anh: 1/64 output.
- Nghi bịa hoặc dịch sai nội dung (1 claim về u insulin), chưa đối chiếu với đoạn gốc.
- **Sửa ở giai đoạn 2:** đưa tiêu đề bài vào prompt và bắt buộc nêu thực thể chính; thêm ví dụ tốt và xấu bằng tiếng Việt (như Prompt 1 của bài báo); phát hiện output không phải tiếng Việt thì gọi lại; `max_tokens` khoảng 768. **Đã làm trong bản nháp Đ12** (`docs/prompts_draft.md`): chạy thử trên 5 đoạn, tỉ lệ claim nêu rõ thực thể chính 0/54 (không-T) → 80/80 (T v2); tác dụng phụ còn thấy: đổi tên bộ phận con thành tên bài ("tủy thượng thận" → "tuyến thượng thận"), cắt cụt câu cảnh báo. Lẫn tiếng Trung xử lý chung bằng `fix_cjk` của `src/llm.py`.

**Kết quả truy xuất** (bước 3, đo 08–09/12 trên test 400; bảng đầy đủ ở `plan_giai_doan_1.md`)
- RRF + rerank: R@1 92,2%, R@10 98,2% (mức bài); 94,8% câu có đoạn đúng trong 5 đoạn đưa vào LLM.
- **Vì sao cao:** 319/400 câu (80%) chứa nguyên văn `keyword` của bài gốc (tên thuốc, cây, bệnh), tên này cũng nằm trong tiêu đề mỗi đoạn. R@1 sau rerank: 97,5% khi câu có keyword, 71,6% khi không. Theo chủ đề: drug 100/100, medicine 99/100, disease 86/100, body-part 84/100. Kho nhỏ (mỗi chủ thể thường một bài) là yếu tố phụ. Đây là đặc điểm do cách ViMedAQA được tạo (câu hỏi đặt từ chính bài viết), cần nêu rõ trong báo cáo.
- **Hệ quả:** truy xuất không còn là chỗ thắt nút, chênh lệch giữa các cấu hình phản ánh cách dùng ngữ cảnh; B2 là baseline mạnh và B1 gần B2 (Hit@5 91,8 so với 94,8); 32% câu có cả 5 đoạn từ cùng một bài nên đồ thị không có cạnh giữa các bài để khai thác.

**Mốc quyết định**
- **08/12 (đã chốt 06/12):** tiếp tục. Giữ Qwen2.5-7B-Instruct-AWQ, giữ 400 câu test, dùng cả 2 GPU.
- **17/12** (dời từ 15/12 ngày 09/12, vì bước 5–6 chưa bắt đầu và Tuấn đang ôm cả baseline lẫn CLAIMS): sau khi sửa prompt, thử CLAIMS trên khoảng 20 câu val, cả top-5 và top-10. **Đồng thời so T và không-T** (chấm tay claim trên khoảng 20 đoạn) và **chạy thử H** trên val: chọn T hay không-T làm mặc định; H luôn được giữ làm một cấu hình vì gần như không tốn thêm. Nếu claim vẫn kém (chấm tay) hoặc CLAIMS thua B2 rõ rệt thì cắt theo thứ tự R → A1 → ablation T (giữ A2), dồn thời gian vào prompt tách claim và tập multi-hop; chỉ đo thêm model khác nếu lỗi ngôn ngữ hoặc lỗi bịa vẫn còn nhiều.
  - **Kết quả 17/12** (20 câu val, Kaggle `vimedqa-04-claims` v7–v9; câu trả lời `outputs/*_val_n20.jsonl`, đồ thị `outputs/graphs/`, nhãn judge `outputs/judge/*_val_n20.jsonl`, báo cáo và tín hiệu R `outputs/claims_val_n20/`). Judge (Gemini 3.5 Flash-Lite), số câu ĐÚNG / MỘT PHẦN / SAI:

    | B0 | B1 | B2 | B2-10 | B\* | A1 | A2 | Full | Full-noT | Full-10 | H |
    |---|---|---|---|---|---|---|---|---|---|---|
    | 7/2/11 | 15/0/5 | 16/2/2 | 17/0/3 | 17/1/2 | 15/1/4 | 13/1/6 | 11/1/8 | 13/2/5 | 11/1/8 | 15/0/5 |

    ROUGE-L: B0 0,424, B2 0,555, B2-10 0,559, A1 0,492, A2 0,459, Full 0,416, Full-noT 0,438, Full-10 0,436, H 0,559. Đọc: tóm tắt làm mất chi tiết (Full kém B2 cả hai độ đo); A1 (claim thô) gần B2; H lấy lại ngang B2 theo ROUGE-L. 20 câu nên nhiễu lớn: sửa reranker (dưới) đổi nhãn 2/20 câu ở Full và H, 5/20 ở Full-10, theo cả hai chiều. **Chưa cắt cấu hình nào**: kết luận "thua rõ rệt" để val 100 (19/12) quyết định.
    - **Sửa trong mốc:** điểm reranker đổi sang logit (fp16 + sigmoid làm 200 điểm tóm tắt thử chỉ còn 48 giá trị khác nhau, thứ hạng claim of interest do quy tắc hòa điểm quyết định; sau sửa 188/200). Lý do và cách làm: `docs/giai_doan_2/README.md`, quyết định 9. Số ở bảng là bản sau sửa.
    - **Hình dạng đồ thị** (T, top-5): trung bình 3,9 claim of interest/câu, 5/20 câu có ≤2; bậc nút lớn nhất trung bình 20 (noT: 13), nên có nút trung tâm nhưng chưa tới mức báo động. Top-10: nén KMeans chạy ở 5/20 câu.
    - **Lỗi điển hình của Full:** câu hỏi có đáp án dạng danh sách bị tóm tắt làm rơi phần lớn mục (`medicine_1292`, lợi ích của Bụp giấm); claim of interest chọn khía cạnh lệch câu hỏi (`medicine_4088`, lá Dưa gang tây: chọn claim về quả, hoa, hạt); tóm tắt thêm chi tiết không có trong đoạn và lẫn chữ Latin ("Marge").
    - **Chẩn đoán Full:** claim có điểm S3 cao nhất chỉ nằm trong claim of interest ở 7/20 câu (đứng đầu 1/20), vì bước xếp lại theo tóm tắt thử ưu tiên claim chung chung cạnh nút trung tâm. **Thêm Full-q, H-q** (claim of interest xếp theo điểm S3; README GĐ2, quyết định 9); Full giữ nguyên như bài báo.
    - **Full-q, H-q trên cùng 20 câu** (Kaggle v10): Full-q 13/2/5 (điểm mềm 0,700, tức ĐÚNG 1 + MỘT PHẦN 0,5; độ đo chính là tỉ lệ ĐÚNG, xem mốc val 100; Full 0,575), ROUGE-L 0,451 (Full 0,416); H-q 15/1/4 (0,775, H 0,750), ROUGE-L 0,558. Full → Full-q đổi nhãn 5 câu: tốt lên 4, kém đi 1 (`medicine_1292`). **Lưu ý:** hai câu tốt lên (`drug_121`, `medicine_9042`) chính là hai câu dùng để chẩn đoán, nên con số này lạc quan; val 100 (80 câu chưa xem) mới là phép thử. Full-q vẫn kém B2 (0,850).
    - **Tốc độ** (2×T4, mỗi GPU một worker): S4–S9 top-5 đủ A1, A2, Full, H khoảng 9–10 phút cho 20 câu, trong đó khoảng 3 phút khởi động model; ước tính test 400 khoảng 2–3 giờ GPU cho S4–S9.
- **Baseline trên val 100 và test 400** (judge, chấm 17/12; nhãn `outputs/judge/{B0,B1,B2,B2-10,Bstar}_{val,test}.jsonl`). Tỉ lệ ĐÚNG (số chính) / điểm mềm, test 400 [CI 95% của điểm mềm]: B0 0,31 / 0,357 [0,31–0,40]; B1 0,79 / 0,806; **B2 0,815 / 0,844 [0,81–0,88]**; B2-10 0,79 / 0,824; B\* 0,89 / 0,904. Test sạch (316 câu), điểm mềm: B0 0,388, B1 0,880, B2 0,910, B2-10 0,886, B\* 0,954. Thứ hạng không đổi giữa tập đủ và tập sạch. B2-10 không hơn B2 (test: kém 2 điểm).
- **Val 100, chốt 17/12 tối** (Kaggle `vimedqa-04-claims` v11, commit `f734e15`; judge 17/12; phân tích tái lập bằng `python -m scripts.analyze_val`; vị trí file: `docs/vi_tri_output.md`). Độ đo chính là **tỉ lệ ĐÚNG** (chốt 09/12); "chưa xem" = 80 câu không thuộc mẫu 20 câu đã dùng để chẩn đoán ở mốc 17/12.

  | Cấu hình | ĐÚNG / MỘT PHẦN / SAI | Tỉ lệ ĐÚNG [CI 95%] | Sạch (78) | Chưa xem (80) | Điểm mềm |
  |---|---|---|---|---|---|
  | B0 | 31 / 12 / 57 | 0,31 [0,23–0,41] | 0,295 | 0,300 | 0,370 |
  | B1 | 75 / 8 / 17 | 0,75 [0,66–0,83] | 0,795 | 0,750 | 0,790 |
  | B2 | 81 / 10 / 9 | 0,81 [0,73–0,88] | 0,821 | 0,812 | 0,860 |
  | B2-10 | 84 / 5 / 11 | 0,84 [0,76–0,91] | 0,885 | 0,838 | 0,865 |
  | B\* | 87 / 3 / 10 | 0,87 [0,79–0,93] | 0,897 | 0,875 | 0,885 |
  | A1 | 76 / 4 / 20 | 0,76 [0,68–0,84] | 0,808 | 0,762 | 0,780 |
  | A2 | 76 / 8 / 16 | 0,76 [0,67–0,84] | 0,769 | 0,787 | 0,800 |
  | Full | 64 / 7 / 29 | 0,64 [0,55–0,73] | 0,667 | 0,662 | 0,675 |
  | Full-q | 71 / 8 / 21 | 0,71 [0,62–0,80] | 0,718 | 0,725 | 0,750 |
  | **H** | 83 / 2 / 15 | **0,83** [0,75–0,90] | 0,846 | 0,850 | 0,840 |
  | H-q | 75 / 8 / 17 | 0,75 [0,66–0,83] | 0,782 | 0,750 | 0,790 |
  | Full-noT | 73 / 6 / 21 | 0,73 [0,64–0,82] | 0,744 | 0,750 | 0,760 |
  | Full-10 | 59 / 9 / 32 | 0,59 [0,49–0,68] | 0,641 | 0,600 | 0,635 |

  So cặp (tỉ lệ ĐÚNG, 100 câu; chênh lệch [CI 95% bootstrap ghép cặp], McNemar):

  | Cặp | Chênh | CI 95% | p | Đọc |
  |---|---|---|---|---|
  | B2 → Full | −0,17 | [−0,27; −0,08] | 0,002 | Full (bài báo) kém B2 rõ rệt; chưa xem: −0,15, p = 0,017 |
  | B2 → H | +0,02 | [−0,05; +0,10] | 0,79 | H ngang B2 |
  | Full → H | +0,19 | [+0,12; +0,28] | < 0,001 | Thêm đoạn top-1 bù gần hết phần mất do tóm tắt |
  | B2 → A1 | −0,05 | [−0,13; +0,02] | 0,33 | Chuyển đoạn thành claim mất ít |
  | A1 → A2 | 0,00 | [−0,09; +0,09] | 1,00 | Đồ thị + tóm tắt phẳng không thêm gì so với claim thô |
  | A2 → Full | −0,12 | [−0,21; −0,02] | 0,029 | **Tóm tắt theo tầng kém tóm tắt phẳng** (phần "multi-level") |
  | Full → Full-q | +0,07 | [0,00; +0,15] | 0,14 | Cùng chiều với chẩn đoán, chưa có ý nghĩa; chưa xem: +0,06 [−0,03; +0,16], p = 0,27 |
  | H → H-q | −0,08 | [−0,15; −0,02] | 0,039 | H-q kém H; chưa xem: −0,10, p = 0,021 |
  | Full → Full-noT | +0,09 | [−0,01; +0,19] | 0,14 | noT nhỉnh hơn, chưa có ý nghĩa |
  | Full → Full-10 | −0,05 | [−0,14; +0,04] | 0,38 | Top-10 không giúp, như B2 → B2-10 (+0,03, p = 0,55) |

  - **Khoảng trống trên câu một đoạn rất hẹp:** B2 0,81 so với trần B\* 0,87 (6 điểm, nhỏ hơn nửa độ rộng CI); chỉ 10/100 câu B2 chưa đúng hoàn toàn mà B\* đúng. Trên ViMedAQA, không cấu hình nào có thể hơn B2 một cách có ý nghĩa ở cỡ mẫu này. Nguyên nhân ở dữ liệu (câu hỏi đặt từ một đoạn, 80% câu nêu tên thực thể, truy xuất gần bão hòa), không ở phương pháp. Nêu rõ trong báo cáo.
  - **Vì sao Full kém A2 (phân tích RQ3):** tách theo độ sâu kế hoạch tóm tắt, Full giảm dần (2–3 tầng: 0,74 điểm mềm, 43 câu; ≥ 4 tầng: 0,64, 49 câu) trong khi A2 không giảm (0,80; 0,83). Lỗi tích lũy khi tóm tắt chồng tóm tắt; nén KMeans chỉ xảy ra ở 1/100 câu nên không phải nguyên nhân. Đây là điểm yếu cấu trúc, không sửa bằng prompt.
  - **Vì sao H-q kém H:** Full-q đặt claim liên quan nhất lên đầu, mà claim đó thường nằm ngay trong đoạn top-1, nên H-q chủ yếu lặp lại đoạn top-1; Full chọn các khía cạnh khác nên bổ sung cho đoạn top-1. Số đo (file đồ thị, trường `sources`): claim of interest đứng đầu thuộc đoạn top-1 ở 70/100 câu với Full-q, 40/100 với Full; tính trên mọi claim of interest: 40% so với 34%. Đây là tương quan, chưa phải chứng minh; nêu như giải thích khả dĩ.
  - **R trên val:** quét ngưỡng theo tỉ lệ ĐÚNG, R(H) đạt 0,830 = chính H (t = 1,332, chọn H ở 34/100 câu), R(Full-q) 0,840, R(Full) không bao giờ chọn Full. Ngưỡng được chọn trên chính tập này, nên đây là số lạc quan; trần chọn tốt nhất từng câu 0,86–0,89.

- **Quyết định 17/12 (Tuấn duyệt), khóa trước khi chạy test.** Nguyên tắc: val dùng để chọn, test chỉ để đánh giá một lần; mọi quy tắc và danh sách cấu hình dưới đây chốt trước khi thấy bất kỳ kết quả CLAIMS nào trên test.
  1. **Giữ T** làm mặc định. Quy tắc đặt trước ở mục T: chỉ xem lại nếu Full-T thua Full-không-T rõ rệt. Full-noT hơn 9 điểm nhưng p = 0,14 (CI chứa 0), nên giữ; chấm tay claim (17/12) nghiêng về T. Báo Full-noT như ablation, nêu thẳng chiều chênh lệch.
  2. **Cấu hình chạy trên test 400:** B0, B1, B2, B2-10, B\* (đã có); **A1, A2, Full, H** (chuỗi RQ1, bắt buộc); **Full-q** (cải tiến của nhóm, chưa khẳng định được trên val, test là phép thử xác nhận); **R(H)** (không tốn GPU).
  3. **Bỏ khỏi test, báo trên val:** H-q (kém H có ý nghĩa trên val; val dùng để loại); Full-10 (kém Full trên val, và B2-10 không hơn B2 ở cả val lẫn test, nên câu hỏi "ngữ cảnh rộng" đã có câu trả lời; tiết kiệm S1–S2 top-10 cho 200 câu test); Full-noT (ablation chỉ trên val, như kế hoạch).
  4. **R khóa:** R(H), tín hiệu = điểm reranker (logit) của câu hỏi với nội dung Full trừ điểm của đoạn top-1, ngưỡng **t = 1,332**; lớn hơn t thì lấy câu trả lời H, không thì B2; câu không có tóm tắt lấy B2. Chọn R(H) theo định nghĩa đã ghi ("Full/H"), không chọn biến thể có điểm val cao nhất (R(Full-q)), để không thêm một lần chọn theo val. Trên val R(H) không hơn H; báo trên test như thử nghiệm phụ, kể cả khi âm.
  5. **So sánh chính trên test** (đặt trước; hiệu chỉnh Holm cho 4 phép so, các phép khác là khám phá): B2 với Full; B2 với H; A2 với Full; Full với Full-q. Báo tỉ lệ ĐÚNG, CI bootstrap ghép cặp, McNemar; trên tập đủ và tập sạch. Không viết "tốt hơn" khi phép so không qua ngưỡng sau hiệu chỉnh.
  6. **Multi-hop 180** (RQ2, nơi đồ thị có lý do để giúp; là thí nghiệm quyết định của câu chuyện "CLAIMS giúp khi nào"): B0, B1, B2, B2-10, B\*, B2g (sinh lại bằng vLLM 0.34.0, quyết định 8 của README GĐ2), A1, A2, Full, Full-q, H, R(H) (cùng t), Fullg (cặp với B2g). Full-10 chỉ chạy nếu còn quota sau khi xong test.
  7. **Không chỉnh thêm prompt hay tham số.** Điểm yếu còn lại (rơi mục khi đáp án dạng danh sách, tóm tắt nhiều tầng mất chi tiết, claim đáp án nằm ngoài top-10) là đặc tính của phương pháp, đưa vào phân tích lỗi.
- **Kết quả CLAIMS trên test 400, 18/12** (Kaggle `vimedqa-04-claims` v13; judge 18/12; tái lập `python -m scripts.analyze_test`, bản in `outputs/phan_tich/analyze_test_1812.txt`). Tỉ lệ ĐÚNG [CI 95%] / tập sạch (316):

  | B0 | B1 | B2 | B2-10 | B\* | A1 | A2 | Full | Full-q | H | R(H) |
  |---|---|---|---|---|---|---|---|---|---|---|
  | 0,312 / 0,339 | 0,790 / 0,864 | **0,815** [0,78–0,85] / 0,892 | 0,792 / 0,861 | 0,887 / 0,943 | 0,723 / 0,778 | 0,650 / 0,690 | **0,620** [0,57–0,67] / 0,687 | 0,675 / 0,725 | 0,797 / 0,864 | 0,800 / 0,877 |

  Bốn phép so chính (Holm, tập đủ; Δ = sau − trước, số câu chỉ trước đúng / chỉ sau đúng): **B2 → Full Δ −0,195 [−0,247, −0,142], 104/26, p Holm < 0,0001**; B2 → H −0,018 [−0,060, +0,025], 39/32, p Holm 0,48; A2 → Full −0,030, 50/38, p Holm 0,48; Full → Full-q +0,055 [+0,013, +0,098], 30/52, p 0,020, p Holm 0,060 (không qua ngưỡng sau hiệu chỉnh). Tập sạch: cùng kết luận (B2 → Full −0,206, p Holm < 0,0001; ba phép còn lại không ý nghĩa). R(H) (t = 1,332) chọn H ở 154/400 câu; B2 → R(H) −0,015 (p 0,36), không hơn H. ROUGE-L, BLEU-4, BERTScore cùng thứ hạng (`outputs/metrics/metrics.csv`). Đọc: tóm tắt làm mất thông tin như ở val (độ phủ 0,95 → 0,76, `scripts/analyze_loss.py`); thêm đoạn top-1 (H) kéo về gần B2 nhưng không vượt.
- **Chốt GĐ3 (CLAIMS-Hop), 18/12, khóa trước khi chạy tập đánh giá** (luật chọn: `docs/giai_doan_3/README.md`, mục 4.2; code chạy eval là commit `b7fdaa5`, chỉ đổi notebook/tham số chạy, không đổi `src/hop.py`, `src/baselines.py`, `scripts/run_baseline.py`, prompt). Dev = val 100 + multi-hop dev 60 (`docs/giai_doan_3/multihop_split.json`); câu trả lời Kaggle `vimedqa-07-hop-answers` v4, judge 18/12 (110 lượt gọi). Mốc so sánh là **B2-gd3** (B2 sinh lại cùng lượt). Tỉ lệ ĐÚNG, thắng/thua so với B2-gd3, McNemar:

  | Cấu hình | Val 100 | Multi-hop dev 60 |
  |---|---|---|
  | B2-gd3 | 0,810 | 0,217 |
  | B2+S | 0,770 (5/9, p 0,42) | 0,233 (6/5, p 1,0) |
  | B2+hop M5 N2 | 0,810 (5/5, p 1,0) | 0,450 (19/5, p 0,007) |
  | B2+hop+S M5 N2 | 0,790 (7/9, p 0,80) | 0,467 (19/4, p 0,003) |
  | **B2+hop M10 N3** | 0,800 (5/6, p 1,0) | **0,550** (25/5, p 0,0003) |
  | B2+hop+S M10 N3 | 0,780 (5/8, p 0,58) | 0,500 (21/4, p 0,0009) |

  1. **Ours = B2+hop, M = 10, N = 3, truy vấn = câu hỏi (q), không gate** (luôn thêm đoạn bước nhảy; val không mất có ý nghĩa nên không cần gate). Cao nhất trên multi-hop dev, không hại val.
  2. **Cấu hình phụ = B2+hop+S, M = 10, N = 3**: giữ thành phần tóm tắt nhiều tầng để đo trên eval xem tóm tắt thêm gì khi đã có bước nhảy (dev: kém Ours 0,05, không ý nghĩa). B2+S bỏ (không giúp cả hai tập dev).
  3. **Chạy eval một lần:** test 400 (cần notebook 06 chấm hop cho test, rồi 07 sinh B2-gd3, Ours, phụ) và multi-hop eval 120 (cùng lượt). Phép so chính, Holm trong nhóm 3: Ours vs B2-gd3 (test 400), Ours vs B2-gd3 (multi-hop eval 120), Ours vs Full (multi-hop eval 120; Full từ `vimedqa-05-multihop` v2, cùng vLLM 0.34.0 nhưng khác lượt). Phụ vs Ours và mọi phép khác là khám phá.
  4. **Lưu ý khi báo:** M10 N3 được chọn trong 5 cấu hình trên 60 câu, nên số dev lạc quan (chọn người thắng); eval 120 là phép thử thật. Đã nhìn đủ 180 câu multi-hop khi phân tích GĐ3 (README mục 1), nhưng tham số chỉ chọn trên dev. Sau khi chạy eval không sửa code, prompt, tham số; kết quả nào cũng báo.
  5. **Kết quả eval (chạy một lần 18/12, Kaggle `vimedqa-07-hop-answers` v5, judge 108 lượt key 2; `python -m scripts.analyze_test`).** Tỉ lệ ĐÚNG, test 400: B2-gd3 0,818, **Ours 0,818**, phụ 0,770; multi-hop eval 120: Full 0,183, B2-gd3 0,242, **Ours 0,467**, phụ 0,475. Ba phép so chính (Holm): Ours vs B2-gd3 test Δ +0,000 [−0,035, +0,033], 23/23, p 1,0 (không hại câu một bước, không giúp); **Ours vs B2-gd3 multi-hop eval Δ +0,225 [+0,117, +0,325], 9/36, p Holm 0,0001**; **Ours vs Full multi-hop eval Δ +0,283 [+0,183, +0,375], 4/38, p Holm < 0,0001**. Khám phá: thêm tóm tắt (phụ) kém Ours trên test Δ −0,048 (40/21, p 0,02) và ngang trên multi-hop eval (+0,008, p 1,0). Số eval thấp hơn dev (0,55 → 0,47), đúng như lưu ý chọn người thắng.
  6. **Kiểm tra phụ và độ đo phụ (18/12).** (a) Mức tăng phụ thuộc cầu nối nguyên văn (`python -m scripts.analyze_hop_eval`, bản in `outputs/phan_tich/analyze_hop_eval_1812.txt`): 35/36 câu Ours thắng có thực thể ẩn nguyên văn trong claim, 33/36 có đoạn ẩn được lấy về; khi đoạn ẩn được lấy (84 câu) B2 0,226 → Ours 0,560, khi không (36 câu) 0,278 → 0,250; chỉ 6/120 câu không có cầu nối nguyên văn nên không đánh giá được trường hợp diễn đạt khác. Theo loại: thuốc–bệnh 0,242 → 0,470 (66 câu), dược liệu–bệnh 0,240 → 0,500 (50 câu). Báo ở Limitations: mức tăng là cận trên cho cầu nối là tên bài nhắc nguyên văn. (b) BERTScore F1 (xlm-roberta-large, chưa rescale; Kaggle `vimedqa-08-bertscore`): test B2-gd3 0,933, Ours 0,933, phụ 0,928, Full 0,920; multi-hop eval B2-gd3 0,884, Ours 0,897, phụ 0,900. ROUGE-L multi-hop eval 0,216 → 0,308, BLEU-4 0,076 → 0,155. Mọi độ đo cùng chiều với judge.
  7. **Còn thiếu trước báo cáo:** chấm tay mù kiểm judge (kappa người–judge), ví dụ định tính (T9).
  8. **Phân tích sau khóa (GĐ4, 18/12; `docs/giai_doan_4/README.md` mục 2, 5.1).** Không chọn, không sửa gì của Ours; mọi phép so đã khóa giữ nguyên. Không tốn GPU.
     (a) **Ablation quy công P-hop:** như Ours nhưng `link_docs` quét thẳng 5 đoạn B2 (điểm = điểm rerank của đoạn) thay cho claim. Bài ẩn trong 10 bài ứng viên đầu (trong ngoặc: 3 bài đầu): eval 120, quét claim 112 (69), **quét đoạn gốc 114 (70)**, chỉ khớp tên nút đồ thị `Full_multihop` 46 (39); dev 60: 54 (36), 57 (39), 23 (19). Claim ∩ đoạn gốc 107, chỉ claim 5, chỉ đoạn gốc 7, không cái nào 1 (dev: 53, 1, 4, 2). Kết luận: mức tăng +0,225 của Ours đến từ mở rộng truy xuất theo tên bài được nhắc trong văn bản đã truy xuất; bước này **không cần** lớp claim hay đồ thị, tóm tắt nhiều tầng không tham gia. Câu "đồ thị cục bộ có ích khi dùng để tìm bằng chứng còn thiếu" bỏ khỏi báo cáo. P-hop ở mức câu trả lời chưa đo (GĐ4 Q3, R5 tùy chọn). Chẩn đoán dev: đoạn ẩn vào 3 đoạn hop ở 38/60 câu; trên 38 câu đó Ours 0,763, B2g 0,737, B\* 0,895 (khác lượt vLLM, chỉ chẩn đoán). Tái lập `python -m scripts.analyze_hop_eval`, bản in `outputs/phan_tich/analyze_hop_eval_gd4_1812.txt`.
     (b) **Ngân sách ngữ cảnh hẹp (ước lượng bằng độ phủ đáp án, val 100):** cắt phần đầu ngữ cảnh thật theo ngân sách (3,25 ký tự/token). Ở 512 token, B2 bị cắt (100/100 câu) vẫn phủ 0,882, hơn tóm tắt Full không bị cắt (0,764); 768 / 1.024 / 1.536 token: B2 0,919 / 0,936 / 0,945. Đoạn đúng đứng hạng 1 trong 5 đoạn B2 ở 81/100 câu (hạng 2: 9, hạng 3: 4, hạng 4: 2, không có: 4). **Không chạy** thiết lập ngân sách hẹp (GĐ4 Q8); đưa bảng vào Appendix như bằng chứng vì sao kết quả khác bài báo, gọi đúng là ước lượng. Tái lập `python -m scripts.analyze_loss --budget`, bản in `outputs/phan_tich/analyze_loss_budget_1812.txt`.
     (c) **Chia theo hạng đoạn đúng (GĐ4 Q14, R8; khám phá, p chưa hiệu chỉnh).** Hạng đoạn đúng trong 5 đoạn B2 (test 400): hạng 1 313 câu, hạng 2–5 66, không có 21. B2 → Full: hạng 1 Δ −0,204 (82/18, p < 0,0001); **hạng 2–5 Δ −0,242 (22/6, p 0,004)**; không có Δ +0,095 (0/2, p 0,50). Tập sạch cùng chiều (hạng 2–5: −0,213, p 0,03). B2 → H: hạng 1 +0,006, hạng 2–5 −0,136 (p 0,08). **Giả thuyết bị bác:** khi đoạn đúng không đứng đầu, tóm tắt không kéo được thông tin lên mà còn thua nhiều hơn; chỉ nhóm không có đoạn đúng (21 câu) Full nhỉnh hơn 2 câu, quá ít để kết luận. Tái lập `python -m scripts.analyze_gold_rank`, bản in `outputs/phan_tich/analyze_gold_rank_1812.txt`.
- **Đăng ký trước GĐ5 (sufficiency), 21/12, ghi trước khi chấm bất kỳ ngữ cảnh nào của test 400 hay multi-hop eval 120** (thiết kế: `docs/giai_doan_5/README.md`).
  1. **Khóa:** prompt `suff-v2` và luật tính nhãn ở commit `8eca829`; code phân tích `scripts/analyze_sufficiency.py` ở commit `5a18f1d`; model `gemini-3.5-flash-lite`, lô 3, nhiệt độ 0. Câu trả lời và nhãn judge đã khóa từ GĐ3.
  2. **Tập:** ngữ cảnh B2, Full trên test 400; B2g, Fullg trên multi-hop eval 120. Chấm một lần; nếu hết hạn mức ngày thì chạy tiếp từ cache, không chấm lại mục đã có nhãn, không phân tích khi chưa đủ.
  3. **Ba phép so chính, Holm trong nhóm 3, McNemar chính xác, CI bootstrap ghép cặp, số chính là tập đủ (báo thêm tập sạch):** C1 P(đủ) B2 → Full, test 400; C2 tỉ lệ ĐÚNG B0 → Full trên S = câu có ngữ cảnh Full `KHONG_DU`, test 400; C3 P(đủ) B2g → Fullg, multi-hop eval 120. S < 40 câu thì C2 chỉ báo mô tả.
  4. **Giả thuyết:** H1: C1 < 0 và C3 < 0. H2: C2 < 0 (Full dưới B0). H2 bị bác khi Δ ≥ 0 hoặc không có ý nghĩa sau Holm. Dev cho dấu ngược H2 (Δ +0,167, 30 câu, p 0,125); giả thuyết giữ nguyên, không đổi chiều.
  5. **Quy lỗi (P3):** mỗi câu không ĐÚNG một nguồn, theo thứ tự: lỗi dữ liệu → truy xuất không đủ → nén (THIEU / ROI_RAC / SAI_LECH) → sinh / suy luận.
  6. **Bộ chấm:** vòng 1 (`suff-v1`) kappa 0,514, dưới ngưỡng 0,6, sửa một lần thành `suff-v2`; vòng 2, 40 mục mới: đồng ý 0,950, **kappa 0,875** (tóm tắt 0,800; đoạn thô 20/20, nhưng cả 20 mục đều `DU`). Hai mục lệch đều là tóm tắt, máy `DU` mà người chấm `KHONG_DU`.
  7. **Người chấm:** Tuấn chấm cả hai vòng (Tuấn xác nhận 21/12, trong lúc lượt test đang chạy, trước khi có bất kỳ kết quả test nào). Lúc commit đăng ký trước, điều kiện này còn để mở vì file chấm được lưu bằng openpyxl. Một người chấm, không mù loại ngữ cảnh.
- **Kết quả GĐ5 (chạy một lần, 21/12; chi tiết và giới hạn: `docs/giai_doan_5/README.md`, mục 12).** C1 P(đủ) B2 → Full, test: 0,948 → 0,677, Δ −0,270 [−0,315, −0,223], 113/5, p Holm < 0,0001. C2 ĐÚNG B0 → Full trên 129 câu ngữ cảnh Full không đủ: 0,233 → 0,318, Δ +0,085 [+0,008, +0,171], 10/21, p Holm 0,071. C3 P(đủ) B2g → Fullg, multi-hop eval: 0,967 → 0,342, Δ −0,625 [−0,708, −0,533], 75/0, p Holm < 0,0001. **H1 xác nhận, H2 bị bác.** Mô tả: nén làm mất thông tin góp 12,5 trong 19,5 điểm khoảng cách B2–Full; khi cả hai ngữ cảnh đều đủ, Full vẫn kém 8,3 điểm (p 0,008, chưa hiệu chỉnh), nên câu "toàn bộ phần kém đến từ mất thông tin" ở GĐ3 đã được đính chính.
- **Kết quả GĐ6, khối K và F (25/12; bảng và cách đọc: `docs/giai_doan_6/README.md`, 5.2).** Đăng ký trước ở mục 5 của file đó, code khóa `ec0e63fe6e`. Gộp 600 câu (400 test + 200 mới): K1 P(đủ) A1 → A1cut −5,3 điểm, p Holm 0,0005; K2 A1cut → TreeCut −1,5, p Holm 0,19; K3 LayerCut → A2 −3,3, p Holm 0,16; K4 ĐÚNG Full → B2cut +20,7, p Holm < 0,0001. Trên 200 câu mới, B2 → Full: ĐÚNG −28,0 (F1), P(đủ) −29,0 (F2), cả hai p Holm < 0,0001. **Kết quả chính lặp lại; không được quy lỗi chính cho việc LLM viết lại.** **Khối V, M (26/12; 5.3), B2 → Full:** ViHERMES ĐÚNG −29,4 (V1), P(đủ) −33,1 (V2, hạ xuống mô tả vì phiếu H4 kappa 0,533, dưới ngưỡng 0,6); Llama 3.1 8B ĐÚNG −28,5 (M1), P(đủ) −29,0 (M2); p Holm của V1, M1, M2 < 0,0001. Khối G (mô tả): rút ngắn claim là chỗ mất lớn nhất ở multi-hop, P(đủ) −40,0. K1 chỉ thấy ở P(đủ), ĐÚNG không đổi trên 600 câu. Phiếu H3 (bước tách claim) dưới ngưỡng, người xác nhận 14/30: P(đủ) của bước đó chỉ là mô tả.
