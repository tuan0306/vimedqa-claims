# Giai đoạn 7: Hướng đi và dàn ý chi tiết của báo cáo

**Trạng thái:** bản 3 (sau khi có kết quả chấm tay trên test), 21/12/2026, Tuấn đã duyệt hướng và tên bài. W2 xong (mục 2), W3 và W3b đã chấm, đều đạt (mục 11, 12). Chưa viết báo cáo.

**Cập nhật 24/12:** dàn ý này chuyển từ Giai đoạn 6 sang Giai đoạn 7. Số liệu và câu kết luận bên dưới là bản trước thực nghiệm bổ sung; phải đối chiếu lại với bảng 5.1 của `docs/giai_doan_6/README.md` trước khi viết. Các chữ "GĐ6" bên dưới chỉ đợt 21/12.

**Chỗ đã lỗi thời sau khối K và F của GĐ6 (25/12).** Bảng này thắng nội dung bên dưới. Dàn ý được viết lại một lần khi khối V và M có đủ nhãn.

| Chỗ trong dàn ý | Đang viết | Phải đổi thành (nguồn: GĐ6, 5.2) |
|---|---|---|
| 1.1; 1.4 bước 3; bảng "Không viết" ở mục 2; L16; 6.3; bảng ở mục 10 | Bằng chứng rơi ở **hai** chỗ: tách claim, và "chọn gốc + tóm tắt" | Bằng chứng hao dần. Chặng A1 → A2 (−14,0 trên test) nay tách thành: rút ngắn −5,2, đồ thị chọn −1,8, xếp theo tầng −3,5, viết lại −3,5. Trên 600 câu, trong ba bước được kiểm định (K1–K3) chỉ **rút ngắn** có ý nghĩa (−5,3; p Holm 0,0005) |
| Đoạn sau L17: "Nhóm không tách được hai phần này" | Chưa tách được chọn và tóm tắt | Đã tách: K2 (đồ thị chọn) p Holm 0,19 và K3 (viết lại) p Holm 0,16, đều không có ý nghĩa |
| Mọi câu quy lỗi cho việc LLM tóm tắt, viết lại | "Tóm tắt làm mất bằng chứng" | Nói "pipeline tóm tắt" làm mất bằng chứng. Riêng thao tác viết lại: P(đủ) −3,3 không có ý nghĩa; ĐÚNG −6,3 (p 0,0018) chỉ là mô tả. Báo cả hai |
| 1.4 bước 1; 6.1; Bảng 1 | Chỉ có B2 so với Full trên test 400 | Thêm B2cut: ở cùng giới hạn độ dài, đoạn thô cắt ngắn 0,822 so với Full 0,615 (600 câu, K4). Đây là câu kết chính. Thêm 200 câu mới: 0,885 → 0,605 |
| L12 | Loại trừ "do ngắn" bằng độ phủ từ vựng trên val | Thay bằng K4, có kiểm định và câu mới |
| Hướng phát triển: "dùng đồ thị để tìm claim" | Suy từ L6, L7, L16 | Chưa có bằng chứng đồ thị chọn tốt hơn danh sách xếp hạng (K2). Giữ như câu hỏi mở |
| Số B2 trên test | 0,815 | 0,815 là bản chính thức; khi so với cấu hình GĐ6 thì dùng bản sinh lại 0,810 (GĐ6, 3.4). Ghi rõ dùng bản nào |

**Đọc nhanh:** mục 1 (hướng đi), mục 4 (dàn ý từng phần), mục 7 (việc cần làm trước khi viết).

---

## 1. Hướng đi

### 1.1 Một câu

> CLAIMS nhận vào ngữ cảnh **đủ** để trả lời và trả ra bản tóm tắt **không còn đủ** ở 30% câu một bước (khoảng 20% sau khi hiệu chỉnh theo người chấm) và 65% câu multi-hop (theo máy). Trên test, bằng chứng rơi ở hai chỗ, tách claim và tóm tắt; xếp tóm tắt thành nhiều tầng không cứu được bằng chứng so với tóm tắt phẳng.

**Tên đề xuất:** *Sufficient In, Insufficient Out: Auditing Multi-Level Summarization on Local Knowledge Graphs for Vietnamese Medical QA*

Tên này giữ đủ từ khóa của đề tài LM03 (QA, local knowledge graph, multi-level summarization). Tên nói **thứ được kiểm toán**, không nói cấu trúc nhiều tầng là thủ phạm (mục 10).

### 1.2 Vì sao chọn hướng này

| Hướng | Đúng đề tài | Bằng chứng | Mới | Kết luận |
|---|---|---|---|---|
| A. "Nhóm cải tiến CLAIMS" (B2 + bước nhảy là đóng góp chính) | Yếu: bước nhảy không dùng đồ thị hay tóm tắt | Mạnh trên multi-hop (+22,5 điểm), 0 trên test | Thấp: truy xuất nhiều bước đã có nhiều (IRCoT, HippoRAG) | Loại làm trục chính, giữ làm kết quả phụ |
| B. "CLAIMS thua RAG thường trên tiếng Việt" | Tốt | Mạnh | Thấp: RAG vs. GraphRAG và GraphRAG-Bench đã báo GraphRAG thường không hơn RAG ở câu tra cứu đơn | Loại: chỉ là một con số |
| **C. Kiểm toán cơ chế: bằng chứng mất ở đâu, bao nhiêu, vì sao** | **Tốt nhất:** đo thẳng vào cơ chế tóm tắt nhiều tầng | Mạnh, có nhãn người kiểm | **Vừa phải**, xem mục 2 | **Chọn** |
| D. "Tóm tắt gây hại hơn không có ngữ cảnh" | Tốt | **Bị bác** (H2) | – | Không dùng; báo H2 bị bác |

### 1.3 Điểm "lạ" làm người đọc chú ý

**Kiểm một lời hứa mà bài gốc không đo.** Bài CLAIMS viết tóm tắt theo tầng *"is capable of capturing all the information in the local connected component"* (phụ lục A), và prompt gốc ra lệnh *"ensuring NO important information is lost. When in doubt, include information"* (Prompt 5). Bài chỉ đo *faithfulness* 0,96, *relevancy* 0,84, *source diversity* 0,96 (Bảng 6): điều được viết ra có đúng, có liên quan, có nhiều nguồn không. **Không độ đo nào hỏi "điều cần để trả lời có còn không".** Nhóm đo đúng câu đó và thấy lỗi nằm ở đó: trong 129 ngữ cảnh tóm tắt không đủ, 118 là do **thiếu**, chỉ 3 là do sai lệch.

**Đi vào đúng hai chỗ tác giả để ngỏ** (mục Limitations của bài): câu hỏi tự do cần *"appropriate evaluation metrics"*, và *"challenging to trace specific claims in the final summary back to exact source sentences"*.

Câu dùng trong Introduction: *"A summary can be faithful, relevant and source-diverse, and still omit the one sentence the question asks for."*

**Phải định nghĩa "faithful"** theo nghĩa của CLAIMS (không bịa). KEEP-Bench dùng cùng chữ này theo nghĩa "giữ đủ bằng chứng"; không định nghĩa thì người đọc sẽ hiểu ngược.

**Không được viết** "tóm tắt của chúng tôi có faithfulness cao": nhóm chưa đo faithfulness trên bản cài của mình.

### 1.4 Mạch truyện (4 bước)

1. **Hiện tượng:** cùng 5 đoạn đầu vào, thay đoạn thô bằng tóm tắt CLAIMS làm tỉ lệ đúng giảm 0,815 → 0,620.
2. **Chẩn đoán:** đo ngữ cảnh đủ / không đủ trước và sau tóm tắt. Các câu bị tóm tắt làm mất bằng chứng chiếm 12,5 trong 19,5 điểm khoảng cách.
3. **Định vị:** đi từng bước trên test, P(đủ) giảm 0,948 → 0,848 (tách claim) → 0,708 (chọn claim gốc và tóm tắt phẳng) → 0,678 (tóm tắt nhiều tầng; bước này không có ý nghĩa thống kê). Trong cây, claim trả lời bị loại khỏi gốc rồi trộn vào tầng 1 đông; ở multi-hop, càng xa gốc càng dễ mất.
4. **Đối chứng tích cực:** thứ giúp câu multi-hop là lấy thêm bằng chứng, giữ nguyên đoạn thô (0,242 → 0,467); và bước đó không cần đồ thị.

### 1.5 Có ích cho ai

| Người đọc | Dùng được gì | Bằng chứng |
|---|---|---|
| Người xây hệ RAG | Bằng chứng vừa cửa sổ ngữ cảnh thì giữ đoạn thô. CLAIMS tốn khoảng 90 lời gọi LLM mỗi câu hỏi, B2 tốn 1, mà tỉ lệ đúng thấp hơn 19,5 điểm | L1, L15 |
| Người vẫn muốn tóm tắt | Để thêm **một** đoạn thô hạng 1 cạnh bản tóm tắt: 0,620 → 0,798, không còn khác B2 có ý nghĩa. Lọc bằng nhãn sufficiency thì **không** đủ: chọn lý tưởng cũng chỉ 0,758 | L13, L14 |
| Người đánh giá GraphRAG | Báo sufficiency cạnh faithfulness; bộ chấm `suff-v2` và phép kiểm ghép cặp dùng lại được | L3, L8 |
| Người làm QA tiếng Việt | 180 câu multi-hop, nhãn lỗi dữ liệu của 500 câu ViMedAQA, code | Mục 5 của báo cáo |

---

## 2. Tính mới: được nói gì, không được nói gì

Tìm ngày 18/12, 21/12 (hai lượt) và 25/12 (GĐ6 T2, thêm bốn dòng cuối trước Nourbakhsh). Đã đọc trọn phần thân của 6 bài: KEEP-Bench, Joren, Zarrinkia, Panthi, Gong, Caruzzo; phụ lục chỉ đọc phần liên quan. Łajewska và Nourbakhsh mới đọc phần đầu.

| Bài gần nhất | Họ làm | Khác biệt của nhóm |
|---|---|---|
| **Man et al., 10/2026 (2610.26827), KEEP-Bench** | **Gần nhất.** Chấm thẳng bản nén có giữ đủ mệnh đề bằng chứng không; 4.102 câu, 17 bộ nén. LLM dưới 10B giữ đủ ở dưới 30% số câu, **dù prompt nén có câu hỏi**. Bằng chứng nằm xa nhau thì càng khó giữ (chỉ thử trên câu hai chuỗi song song, 3 model) | Họ thử từng bộ nén một lần, câu hỏi được thiết kế để khó, hơn một nửa dùng thực thể hư cấu. Nhóm kiểm **bên trong một pipeline đồ thị nhiều bước đã công bố**: mất ở bước nào, ở vị trí nào, chiếm bao nhiêu trong khoảng cách độ đúng. Hai kết quả độc lập cùng chiều |
| Joren et al., ICLR 2025 (2411.06037) | Khái niệm *sufficient context*; chấm ngữ cảnh truy xuất, phân tầng lỗi RAG | Khái niệm là của họ, phải ghi rõ. **Định nghĩa của nhóm khác:** họ chỉ cần *tồn tại một đáp án hợp lý*, không cần đáp án mẫu; nhóm đòi đúng ý của đáp án mẫu, gần với *entailment* trong bài họ hơn. Báo cáo gọi rõ là *answer-conditioned sufficiency*. Họ cũng thấy chỉ dùng nhãn đủ / không đủ để chặn câu trả lời có thể làm giảm kết quả, cùng chiều với L14 |
| Zarrinkia et al., 2026 (2603.14045) | Tách lỗi Graph-RAG: 73–84% lỗi của model 8B xảy ra dù đáp án có trong ngữ cảnh. Đo bằng khớp chuỗi đáp án | Ngữ cảnh của họ (KET-RAG) có tóm tắt cộng đồng **nhưng kèm** đoạn thô; họ xếp các hệ chỉ trả bản tóm tắt hoặc đoạn phẳng ra ngoài phạm vi phương pháp. Với hệ **thay** đoạn thô bằng tóm tắt, nút thắt là bằng chứng bị mất. **Điểm đối thoại hay nhất của báo cáo** |
| Panthi & Abdelfattah, 2026 (2606.21807) | Giữ nguyên bản nén, đổi 8–20 model đọc: nén vừa cứu vừa làm hỏng câu trả lời, mức khác nhau theo model (HotpotQA: cứu 19,1% mọi cặp, hỏng 35,7% cặp vốn đúng) | Cảnh báo trực tiếp cho nhóm: **khoảng cách độ đúng chỉ đúng với một model đọc**. Nhãn sufficiency chấm ngữ cảnh nên không phụ thuộc model đọc. Ở nhóm: Full hỏng 104/326 = 31,9%, cứu chỉ 26/400 = 6,5% |
| Gong et al., 2026 (2611.25151) | Rate–distortion cho tóm tắt phân cấp trên văn bản dài; dùng cây tóm tắt để truy xuất thì tốt hơn embedding | Ở bước cuối họ **dùng cây để tìm rồi trả về văn bản gốc**, không đưa bản tóm tắt cho model đọc. Khớp với khuyến nghị của nhóm: cấu trúc để tìm, đoạn thô để trả lời |
| Łajewska et al., Findings of EMNLP 2025 (2503.19114) | Nén prompt làm mất chi tiết | Không xét đồ thị hay tóm tắt theo tầng |
| Caruzzo et al., 2026 (2607.09349) | *Deceptive grounding*: câu trả lời gán bằng chứng của thuốc Y cho thuốc X, qua được mọi phép kiểm faithfulness. Khi bằng chứng của X có đầy đủ thì lỗi còn tối đa 6,4%; Qwen2.5-7B lên tới 66,3% ở điều kiện xấu nhất | Nhóm thấy chính bước tóm tắt **tạo ra** điều kiện đó: `medicine_3101`, bằng chứng về cải trời bị mất, còn lại câu về núc nác, và model trả lời thành phần của núc nác cho cải trời. Một ví dụ, không phải tỉ lệ |
| **Nishida et al., TACL 2026** (`2026.tacl-1.29`), *Dissecting GraphRAG* | Đổi từng mô-đun GraphRAG. Báo cáo theo mẫu cố định hơn GPT-4o-mini viết ở gần như mọi thiết lập (tốt nhất: 56,7 so với 33,5 trên CDR-QA; 26,7 so với 26,5 trên DocRED-QA); bản LLM viết hay bỏ sót chi tiết | Báo cáo của họ là đơn vị truy xuất; họ không đo bằng chứng còn hay mất sau từng thao tác. Cùng chiều thì viết "in line with" |
| **NavTree**, Jayraj et al., 2026 (2610.06902) | Dùng cây để tìm đường, chỉ trả đoạn gốc: hơn RAPTOR ở cùng ngân sách từ 512 token. Nhưng xét từng nút thì tóm tắt lại nhỉnh hơn (55,7% so với 50,4%) | Truy xuất trong một tài liệu dài. Khuyến nghị "cấu trúc để tìm, nguyên văn để đọc" là của họ và Gong et al., nhóm chỉ đồng tình; phải nêu cả kết quả ngược chiều |
| F-GraphRAG, Findings of EMNLP 2026 (`2026.findings-emnlp.2253`) | Tỉ lệ sự kiện còn lại sau trích xuất và sau chọn lọc | Dừng ở truy xuất, không có bước tóm tắt |
| *When Does Graph Retrieval Become Answer-Supporting Evidence?*, NeurIPS 2026 (chỉ có abstract); GRACE, 2611.27350 (đọc phần đầu) | Đủ bằng chứng chưa chắc trả lời đúng; liên quan không phải là đủ | Đo ở truy xuất và đồ thị dựng sẵn, không đo tóm tắt |
| Nourbakhsh et al., BioNLP 2026 (2606.04127) | RAG y sinh chỉ hơn không truy xuất 1–2 điểm | Ở dữ liệu này truy xuất giúp nhiều (0,313 → 0,815), nên chỗ hỏng nằm sau bước truy xuất, không phải do RAG vô ích |

**Không dùng chữ "first".** KEEP-Bench đã chấm trực tiếp bằng chứng sau khi nén. Câu dùng được: *"KEEP-Bench shows that single compressors drop evidence; we locate where a published multi-level graph pipeline drops it, and how much of the accuracy gap those losses account for."*

| Không viết | Viết thay |
|---|---|
| CLAIMS sai / kém nói chung | Trong thiết lập này, bản cài lại của nhóm không chuyển giao được |
| Đồ thị giúp tìm cầu nối | Tên cầu nối có sẵn trong văn bản; quét đoạn thô cho ứng viên tương đương |
| Mất thông tin **gây ra** 64% khoảng cách | Câu bị tóm tắt làm mất bằng chứng **chiếm** 64% khoảng cách (phép cộng, không phải nhân quả) |
| Full tốt hơn B0 khi ngữ cảnh không đủ | Không có bằng chứng tóm tắt thiếu kéo xuống dưới mức không ngữ cảnh (p Holm 0,071) |
| Cấu trúc nhiều tầng làm mất bằng chứng | Nhiều tầng không giữ bằng chứng tốt hơn phẳng (0,678 so với 0,708; p Holm 0,20). Phần mất có ý nghĩa nằm ở tách claim và ở bước chọn gốc + tóm tắt |
| Tóm tắt là nguyên nhân duy nhất | 10,0 trong 27,0 điểm P(đủ) đã mất trước đó, ở bước tách claim |
| Độ sâu là nguyên nhân | Độ sâu **đi cùng** mất bằng chứng; phân tích khám phá |
| Novel, first, breakthrough, outperform (cho Ours nói chung) | Nêu con số và tập dữ liệu |
| Chọn gốc theo câu hỏi (Full-q) cải thiện CLAIMS | Tăng 5,5 điểm nhưng không có ý nghĩa sau hiệu chỉnh (p Holm 0,060) |
| Cổng sufficiency sẽ cứu được tóm tắt | Cổng lý tưởng 0,758 vẫn kém B2 0,815 (p 0,006) |

---

## 3. Luận điểm và bằng chứng

Số ở giữa hai mức làm tròn lên (319/400 = 0,798); bản in và tài liệu GĐ3–GĐ5 có chỗ ghi 0,797, 0,677, 0,312, 0,887 do cách làm tròn của Python. "Đặt trước" = ghi phép so trước khi chạy tập đánh giá. "Khám phá" = làm sau khi đã thấy kết quả, p chưa hiệu chỉnh.

| # | Luận điểm | Số chính | Loại | Nguồn (`outputs/phan_tich/`) |
|---|---|---|---|---|
| L1 | Tóm tắt CLAIMS kém đoạn thô trên câu một bước | 0,815 → 0,620; Δ −0,195 [−0,247, −0,142]; p Holm < 0,0001; tập sạch −0,206 | Đặt trước | `analyze_test_1812` |
| L2 | Vẫn kém khi có đủ đoạn của cả hai bài | eval 120: 0,708 → 0,358 (180 câu: 0,722 → 0,372; 71/8; p < 0,001) | Khám phá | `analyze_multihop_1812` |
| L3 | Tóm tắt làm ngữ cảnh đủ thành không đủ | Test 0,948 → 0,678 (113/5); multi-hop 0,967 → 0,342 (75/0); cả hai p Holm < 0,0001. Tức **113/379 = 30%** và **75/116 = 65%** ngữ cảnh đủ bị hỏng, theo máy. **Người xác nhận 27/40**, nên test còn khoảng 76/379 = **20%** [16%, 24%] (mục 12) | Đặt trước | `analyze_sufficiency_confirm_2112` |
| L4 | Nhóm câu bị mất bằng chứng chiếm phần lớn khoảng cách | Test 12,5/19,5 điểm (64%); multi-hop 30,0/35,0 (86%), theo máy. Hiệu chỉnh theo người trên test: khoảng 12,0 điểm [7,8, 16,2] (mục 12) | Khám phá | như trên |
| L5 | Còn một phần không do mất bằng chứng | Cả hai đủ (266 câu): 0,853 → 0,771; Δ −0,083 [−0,143, −0,026]; p 0,008 | Khám phá | như trên |
| L6 | Càng xa gốc càng dễ mất | Multi-hop, P(còn đủ): gốc 0,88 (16 câu), tầng 1 0,70 (20), tầng 2+ 0,19 (26), ngoài cây 0,15 (54) | Khám phá | `analyze_depth_2112` |
| L7 | Câu một bước: claim đúng được chọn rồi bị trộn mất | 165/375 câu (4 trong 379 câu đủ không có từ nội dung để định vị) có claim đáp án trong top-10 nhưng không làm gốc vì là láng giềng của gốc khác. Tầng 1 có > 20 claim: P(còn đủ) 0,56 (80 câu); ≤ 20: 0,77 (123) | Khám phá | như trên |
| L8 | Lỗi là thiếu, không phải bịa | Test: 118/129 thiếu, 8 rời rạc, 3 sai lệch | Khám phá | `analyze_sufficiency_confirm_2112` |
| L9 | Bản tóm tắt thiếu không kéo xuống dưới mức không ngữ cảnh | 0,233 → 0,318; p Holm 0,071: **giả thuyết H2 bị bác** | Đặt trước | như trên |
| L10 | Lấy thêm bằng chứng thì giúp, và không hại câu một bước | Multi-hop eval 0,242 → 0,467; Δ +0,225 [+0,117, +0,325]; p Holm 0,0001. Test 0,818 → 0,818 (23/23) | Đặt trước | `analyze_test_1812` |
| L11 | Bước nhảy đó không cần đồ thị | Bài ẩn trong 10 ứng viên (eval 120): quét claim 112, quét đoạn thô 114, khớp tên nút 46 | Khám phá, chỉ mức truy xuất | `analyze_hop_eval_gd4_1812` |
| L12 | Không phải chỉ do thiếu áp lực độ dài | Val: cắt B2 còn 512 token vẫn phủ 0,88 đáp án; tóm tắt không cắt phủ 0,76 | Khám phá, độ đo từ vựng | `analyze_loss_budget_1812` |
| L13 | Một đoạn thô cạnh tóm tắt lấy lại gần hết | Test: Full 0,620 → H 0,798, Δ +0,178 [+0,130, +0,220], p < 0,0001; H so với B2 −0,018 [−0,060, +0,025], p 0,48 | Khám phá | `outputs/judge/` |
| L14 | Biết trước câu nào thiếu cũng không cứu được tóm tắt | Cổng lý tưởng (đủ thì dùng tóm tắt, không thì đoạn thô): test 0,758 so với B2 0,815, Δ −0,058 [−0,095, −0,020], p 0,006; multi-hop 0,675 so với 0,708 | Khám phá | `analyze_depth_2112` |
| L15 | CLAIMS đắt hơn nhiều | Test 400: 26.286 (tách claim, triple) + 4.000 (xếp hạng claim gốc) + 5.243 (tóm tắt) + 400 (trả lời) = 35.929 lời gọi, khoảng 90 mỗi câu; B2 gọi 1. Tách claim có thể làm sẵn một lần cho cả kho, khi đó còn khoảng 24 mỗi câu | Mô tả | `outputs/claims_test/report_test_k5.json` |
| L16 | Bằng chứng rơi ở hai bước, không phải ở việc chia tầng | Test, P(đủ): B2 → A1 −0,100 (43/3), p Holm < 0,0001; A1 → A2 −0,140 (67/11), p Holm < 0,0001; A2 → Full −0,030 (43/31), p Holm 0,20. Tập sạch cùng chiều: −0,082 / −0,152 / −0,022. Tỉ lệ ĐÚNG đi cùng: −0,092 / −0,073 / −0,030 | Khám phá, cách đọc chốt trước (mục 10) | `analyze_depth_2112` |
| L17 | Chọn claim gốc theo độ liên quan với câu hỏi giúp một phần, chưa chắc chắn | Test: Full 0,620 → Full-q 0,675, Δ +0,055 [+0,013, +0,098], 30/52, p 0,020, **p Holm 0,060: không có ý nghĩa**; vẫn thấp hơn B2 (84/28). Multi-hop eval: 0,183 → 0,183 (9/9) | Đặt trước (so với B2: khám phá) | `analyze_test_1812` |

A1 → A2 gồm **hai** thay đổi cùng lúc: chỉ giữ claim gốc cùng thành phần liên thông của nó, và tóm tắt. Nhóm không tách được hai phần này. Nhãn A1, A2 chỉ có trên test một bước; multi-hop chưa biết mất ở bước nào.

**Không phải do cài đặt cắt cụt.** Câu có ít nhất một bản tóm tắt không kết thúc bằng dấu câu (63 câu): còn đủ 0,698; câu không có (316): 0,703. Bước nén KMeans chỉ chạm 6 câu đủ trên test.

**Không chỉ do câu xa gốc vốn khó hơn (multi-hop).** Với đoạn thô, câu có claim ngoài cây đúng 0,778, câu có claim ở gốc đúng 0,750; sau tóm tắt là 0,278 và 0,562. Riêng tầng 2+ khó hơn sẵn (0,538). Trên test thì độ khó có lệch (0,875 / 0,833 / 0,667), nên không dùng test để nói về độ sâu.

**L6 bền với cách định nghĩa:** đổi cách phá hòa, hoặc chỉ giữ claim phủ ≥ 0,5 đáp án, thì tầng 2+ và ngoài cây trên multi-hop vẫn ở 0,10–0,22, gốc vẫn 0,85–0,91. Trên test, tầng 2+ chỉ có 12 câu nên không nói gì về nó. Mốc 20 claim ở L7 chọn sau khi xem số liệu, phải ghi rõ.

---

## 4. Dàn ý từng phần

Giới hạn 4 trang, chỉ trừ References. Ngân sách khoảng 2.500 từ, cộng 2 hình và 2 bảng. Mức này sát giới hạn, chưa dàn trang thử; nếu tràn thì chuyển Bảng 2 xuống Appendix và giữ các con số của nó trong 6.2. Thứ tự mục theo yêu cầu giảng viên.

### Abstract (150 từ)

Bản nháp:

> Graph-based RAG systems replace retrieved passages with summaries and evaluate them for faithfulness and relevance. We ask whether summaries still contain enough evidence to answer. We re-implement CLAIMS, which summarizes a local claim graph layer by layer, for open-ended Vietnamese medical QA, and label the same evidence as sufficient or insufficient before and after summarization. Given identical passages, summaries lower accuracy from 81.5% to 62.0%. An LLM rater finds that they make 30% of sufficient contexts insufficient on single-passage questions (about 20% after human correction) and 65% on two-article questions, mostly by omission. On single-passage questions, evidence disappears when passages become claims and again when claims are selected and summarized; layering retains no more than flat summarization. Restoring one passage beside the summary recovers accuracy to 79.8%. On two-article questions, retrieving passages for mentioned entities, unsummarized, raises accuracy from 24.2% to 46.7%. Summarization-based RAG should report evidence sufficiency alongside faithfulness.

### 1. Introduction (350 từ)

1. **Mở đầu bằng vấn đề cụ thể:** hỏi "điều trị nấm nhẹ bằng Comozol bao lâu". Từ cùng 5 đoạn nguồn, đoạn thô cho "1 tuần" (đúng), tóm tắt phẳng cho "2 đến 3 tuần", tóm tắt nhiều tầng cho "3 đến 4 tuần". Trỏ Hình 1.
2. **Khoảng trống:** CLAIMS và các hệ tương tự đo faithfulness, relevancy; không đo sufficiency. CLAIMS mới thử trên trắc nghiệm tiếng Anh, và chính tác giả nêu câu hỏi mở là hạn chế.
3. **Câu hỏi nghiên cứu:**
   - **RQ1.** Tóm tắt nhiều tầng trên đồ thị cục bộ có chuyển sang QA y khoa tiếng Việt, câu hỏi mở không?
   - **RQ2.** Bằng chứng mất bao nhiêu, ở bước nào của pipeline và ở vị trí nào trong cây tóm tắt?
   - **RQ3.** Khi truy xuất thiếu bằng chứng, cái gì giúp, và có cần đồ thị không?
4. **Đóng góp (3 gạch đầu dòng):**
   - Phép kiểm ghép cặp sufficiency trước / sau tóm tắt, có người kiểm bộ chấm trên test (kappa 0,75; xác nhận 27/40 câu bị mất).
   - Phân tích cơ chế: khoảng cách B2–Full theo nhóm, bằng chứng mất ở từng bước, và sống sót theo vị trí trong cây.
   - Đối chứng truy xuất cho thấy bước nhảy theo tên được nhắc giúp câu multi-hop mà không cần đồ thị; kèm 180 câu hỏi multi-hop tiếng Việt.

### 2. Problem Description (200 từ + Hình 1)

- **Đầu vào:** câu hỏi *q* tiếng Việt, kho *D* gồm 2.665 bài youmed.vn. **Đầu ra:** câu trả lời tự do 1–3 câu.
- **Hình thức:** truy xuất *P(q)* gồm 5 đoạn; hàm biến đổi ngữ cảnh *T*; câu trả lời *a = LLM(q, T(P))*. Báo cáo chỉ thay *T*, giữ *P* và LLM.
- **Định nghĩa đủ** (*answer-conditioned*, chặt hơn định nghĩa của Joren et al.): *T(P)* đủ nếu chứa ý chính của đáp án mẫu, gắn đúng đối tượng được hỏi (danh sách: ít nhất một nửa số mục; multi-hop: thêm câu nối tới thực thể ẩn).
- **Phạm vi:** QA trên kho đóng, một LLM 7B. **Ngoài phạm vi:** tư vấn lâm sàng, cập nhật kiến thức y khoa.
- Ví dụ vào / ra bắt buộc: dùng Hình 1.

### 3. Related Work (230 từ, 3 đoạn, viết theo ý chứ không theo bài)

1. **Tóm tắt và đồ thị trong RAG:** RAPTOR, GraphRAG, SiReRAG, CLAIMS; hai nghiên cứu so sánh RAG và GraphRAG.
2. **Nén làm mất gì:** RECOMP, Łajewska, KEEP-Bench, Panthi, Gong. Khác: họ xét từng bộ nén, không định vị chỗ mất trong một pipeline đồ thị nhiều bước.
3. **Lỗi do ngữ cảnh hay do model:** Joren, Zarrinkia, Nourbakhsh. Kết bằng câu đối thoại với Zarrinkia (mục 2).

### 4. Method (300 từ)

- **CLAIMS cài lại:** tách claim kèm triple → gộp trùng, gộp thực thể (UPGMA 0,8) → rerank, lấy top-10 → bỏ claim là láng giềng của claim hạng cao hơn, còn lại là *gốc* → tóm tắt từ tầng ngoài vào gốc.
- **Khác bài gốc:** prompt tiếng Việt có neo tiêu đề bài; không viết lại câu hỏi hay HyDE; Qwen2.5-7B thay Mistral-7B; câu hỏi mở. Lý do cài lại: link code của bài không truy cập được.
- **Kiểm toán sufficiency:** bộ chấm Gemini 3.5 Flash-Lite thấy câu hỏi, đáp án mẫu, ngữ cảnh; không thấy câu trả lời hay tên cấu hình. Model chép bằng chứng cho từng ý, nhãn do luật cố định tính. Người kiểm: 40 mục dev (kappa 0,875), 40 mục test (kappa 0,75), và 52 mục Full trên test để hiệu chỉnh tỉ lệ mất.
- **Đối chứng truy xuất (Mention-Hop):** tìm tên bài khác được nhắc trong claim của 5 đoạn, lấy 10 bài đầu, thêm 3 đoạn điểm rerank cao nhất vào **sau** 5 đoạn gốc. Không thêm lời gọi LLM ngoài bước tách claim đã có.

### 5. Experimental Setup (350 từ)

- **Dữ liệu:** ViMedAQA, 400 câu test (100 mỗi chủ đề), 100 câu val; tập sạch 316 câu sau khi bỏ câu lỗi (kappa trước phân xử 0,50; phân xử không mù). Multi-hop: 180 câu do Claude Opus 5.5 sinh từ cặp bài, chia 60 dev / 120 eval, lọc để bài thứ hai không lọt top-5.
- **Truy xuất chung:** BM25 + bge-m3, RRF, bge-reranker-v2-m3, top-5; Recall@10 mức bài 98,2% trên test.
- **Cấu hình:** bảng nhỏ hoặc một câu mỗi cấu hình: B0, B1, B2, A1, A2, Full, Full-q, H, Gold; hậu tố *g* là đủ đoạn của hai bài.
- **Độ đo:** tỉ lệ ĐÚNG do LLM chấm (số chính); ROUGE-L là một cột của Bảng 1 (giảng viên yêu cầu độ đo tự động phổ biến); BLEU, BERTScore ở Appendix. Người–judge: một bước đồng ý 94,2%, kappa 0,83 (120 câu); multi-hop 80,0%, kappa 0,54 (60 câu).
- **Thống kê:** McNemar chính xác, Holm trong từng nhóm phép so đặt trước, CI bootstrap ghép cặp 95%. Nói rõ phân tích nào là khám phá.
- **Tái lập:** greedy, seed 42, vLLM trên 2 × T4; cache là bản gốc vì vLLM không tất định theo lô.

### 6. Results and Analysis (700 từ, phần quan trọng nhất)

Mỗi đoạn mở bằng một câu kết luận in đậm.

**6.1 Summaries do not replace passages (RQ1).** Bảng 1. Chuỗi B2 0,815 → A1 0,723 → A2 0,650 → Full 0,620: trên test mỗi bước đều thấp hơn bước trước (trên multi-hop thì không: A1 bằng B2, 0,242), nhưng A2 → Full không có ý nghĩa (p Holm 0,48 trong nhóm phép so đặt trước; bản in độ sâu ghi 0,24 vì hiệu chỉnh trong nhóm ba bước, báo cáo chỉ dùng 0,48), nên **không** viết "tóm tắt theo tầng tệ hơn tóm tắt phẳng". Thêm đoạn top-1 vào tóm tắt (H 0,798) lấy lại gần hết (L13). Nêu L2 và một câu chi phí (L15). **Báo đủ bốn phép so đặt trước trên test** (Holm): B2 → Full < 0,0001; B2 → H 0,48; A2 → Full 0,48; Full → Full-q 0,060.

**6.2 Most of the gap falls where evidence was lost (RQ2).** Bảng 2, L3–L5, L8. Báo cả số của máy và số hiệu chỉnh theo người (mục 12). Nói thẳng phần 5,5 điểm còn lại khi cả hai đủ: có thể do tóm tắt loãng hoặc bộ chấm dễ với tóm tắt, chưa tách được.

**6.3 Evidence is lost at two steps, and layering does not save it (RQ2).** Hình 2a, L16 (ghi rõ theo bộ chấm tự động): nêu cả ba bước, gồm bước không có ý nghĩa. Sau đó Hình 2b, L6–L7, chỉ để mô tả vị trí. Giải thích:
- Câu một bước: các claim cùng nói về một thuốc nên là láng giềng của nhau. Loại láng giềng để tránh trùng lặp cũng loại luôn claim trả lời, rồi trộn nó với hàng chục claim khác. Full-q (L17) can thiệp đúng chỗ này: chọn gốc theo câu hỏi tăng 5,5 điểm, cùng chiều với cách giải thích nhưng không qua ngưỡng Holm, và không giúp multi-hop. Chưa chấm sufficiency cho Full-q nên không nói nó giữ được bằng chứng.
- Multi-hop: 80/116 câu có claim đáp án ở tầng 2+ hoặc ngoài cây.
- Prompt tóm tắt theo tầng (của bài gốc cũng vậy) không có câu hỏi, dù ra lệnh giữ hết. Đây có thể là một lý do, chưa có thí nghiệm riêng; KEEP-Bench cho thấy có câu hỏi trong prompt thì model dưới 10B vẫn làm rơi nhiều, nên **không** viết như nguyên nhân chính.
- Ưu tiên claim gần gốc là **chủ ý** của thiết kế gốc; nhóm chỉ ra cái giá của nó khi claim trả lời không ở gần gốc.

**6.4 Missing evidence must be retrieved, not summarized (RQ3).** L10, L11. Thêm tóm tắt vào Ours không giúp trên multi-hop (0,475) và thấp hơn trên test (0,770; khám phá). Ghi rõ tập multi-hop thuận lợi cho phép khớp tên: 114/120 câu có tên thực thể ẩn nguyên văn trong claim.

**6.5 Error analysis.**
- 152 câu Full không đúng: lỗi dữ liệu 53, truy xuất 5, nén 53 (47 thiếu, 4 rời rạc, 2 sai lệch), sinh câu trả lời 41.
- **Điển hình:** thiếu, 118/129 trên test; ví dụ `drug_8297` ở Appendix. Hình 1 cho thấy bằng chứng mất dần qua từng bước.
- **Hiếm nhưng nguy hiểm:** `drug_9595`. Nguồn: Dentanalgi dùng được khi cho con bú; câu cấm thuộc về Dexlacyl (betamethason). Tóm tắt viết Dentanalgi "không được khuyến nghị cho phụ nữ cho con bú", kèm cả betamethason. Trích Caruzzo et al.
- **Mất bằng chứng dẫn tới gán nhầm thực thể:** `medicine_3101`. Câu hỏi về vỏ rễ cải trời (triterpenes, sterol). A1 còn đủ; ở A2 và Full câu đó mất, câu về vỏ rễ **núc nác** còn; cả hai cấu hình trả lời "chrysin, baicalein, biochanin-A, acid ellagic". Đây đúng dạng *deceptive grounding* của Caruzzo et al.
- **Rời rạc:** `mhf_017`, tóm tắt giữ "suy thận cấp" nhưng mất liên hệ với Albendazol.
- **Mention-Hop thất bại:** `disease_15617`, đoạn thêm vào làm lệch trọng tâm câu trả lời.

### 7. Conclusion and Future Work (180 từ)

- Trả lời RQ1–RQ3, mỗi câu hỏi một câu. Một câu khuyến nghị (mục 1.4).
- **Limitations (bắt buộc, gọn):** một LLM trả lời (Panthi & Abdelfattah: khoảng cách do nén đổi theo model đọc), một nguồn dữ liệu; bản cài lại chưa đối chiếu được với số của bài gốc; câu multi-hop do LLM sinh, không có người kiểm độc lập, thuận lợi cho khớp tên; judge multi-hop chỉ đạt kappa 0,54; bộ chấm sufficiency khắt khe hơn người, nên tỉ lệ mất một bước báo kèm số hiệu chỉnh, còn số multi-hop và số từng bước (A1, A2 mỗi loại chỉ 10 mục người kiểm) chưa hiệu chỉnh; bộ chấm gán nhầm ý giữa các câu cùng lô ở 5/400 câu test; phân tích độ sâu là khám phá, dùng độ phủ từ vựng.
- **Hướng phát triển, mỗi ý bám một kết quả:**
  - dùng đồ thị để **tìm** claim, rồi trả về câu gốc hoặc giữ claim top-10 nguyên văn (từ L6, L7, L16; cùng hướng với Gong); đưa câu hỏi vào prompt tóm tắt là phép thử kèm theo, KEEP-Bench cho thấy riêng nó chưa đủ;
  - tóm tắt kèm đoạn thô, thay vì chọn một trong hai (từ L13, L14);
  - cầu nối không nguyên văn, nơi đồ thị có thể có ích (từ L11);
  - tài liệu dài vượt cửa sổ, và dữ liệu như ViHERMES.

### 8. Summarization of the Proposed Method (70 từ)

Mention-Hop trong 3 câu: giữ đoạn thô, thêm đoạn của bài được nhắc tên, không tóm tắt. Kèm số L10 và một câu thừa nhận quét đoạn thô cho ứng viên tương đương. Không gọi là "cải tiến CLAIMS nhờ đồ thị".

### 9. Data, Source Code and Notebook (30 từ)

Link Google Drive; nhắc license CC BY-NC 4.0 của ViMedAQA.

### Appendix (không chứa nội dung bắt buộc)

A. Prompt. B. Bảng đủ cấu hình và ROUGE-L, BLEU, BERTScore. C. Multi-hop 180 câu và 4 phép so đặt trước (không phép nào có ý nghĩa). D. Bảng ngân sách ngữ cảnh (L12). E. Kiểm độ bền của phân tích độ sâu. F. Quy trình chấm tay, gồm vòng 1 của bộ chấm sufficiency kappa 0,51 rồi sửa prompt một lần. G. Thêm ví dụ.

---

## 5. Hình và bảng

**Hình 1 (hai cột): pipeline trên một câu thật, `drug_8906`.** Vừa là sơ đồ kiến trúc, vừa là ví dụ vào / ra.

| Bước | Nội dung thật | Đủ? |
|---|---|---|
| Câu hỏi | Thông thường, thời gian điều trị bằng Comozol đối với các bệnh nấm nhẹ là bao lâu? | |
| Đáp án mẫu | 1 tuần | |
| B2, đoạn nguồn | "1 tuần đối với các bệnh nấm nhẹ. 2 đến 3 tuần đối với lang ben. 3 đến 4 tuần đối với bệnh nấm da thân" → trả lời **1 tuần** | đủ |
| A1, claim | `c3` tách đúng, đứng đầu danh sách claim → trả lời **1 tuần** | đủ |
| Chọn gốc | `c3` (7,80) là láng giềng của `c4` (lang ben, 2 đến 3 tuần; 8,70) nên không làm gốc | |
| A2, tóm tắt phẳng | mất câu "1 tuần đối với bệnh nấm nhẹ" → trả lời **2 đến 3 tuần** | không đủ |
| Full, tóm tắt nhiều tầng | mất câu đó, còn viết 3 – 4 tuần "phù hợp với các bệnh nấm da nhẹ đến vừa" → trả lời **3 đến 4 tuần** | không đủ |

Chú thích phải ghi: ví dụ được **chọn**, không ngẫu nhiên, trong 14 câu sạch có cùng kiểu (đủ và đúng ở B2, A1; không đủ và sai ở A2, Full). Bộ chấm xếp câu này là "rời rạc" chứ không phải "thiếu", vì "1 tuần" vẫn xuất hiện ở một câu khác không nói về bệnh nấm nhẹ.

Ví dụ cũ `drug_8297` (Cimetidine MKP) chuyển xuống Appendix: nó vẫn đủ ở A2, chỉ mất ở bước nhiều tầng, là bước không có ý nghĩa thống kê, nên không đại diện cho kết luận.

**Hình 2 (một cột, hai ô).** Ô (a): P(đủ) và tỉ lệ ĐÚNG trên test theo bước B2, A1, A2, Full, hai đường, thanh CI 95%. Ô (b): P(còn đủ) theo vị trí claim chứa đáp án. Trục ngang ô (b): gốc, tầng 1, tầng 2+, ngoài cây; hai chuỗi: test, multi-hop; thanh CI 95%, ghi *n* dưới mỗi cột. Đọc được khi in đen trắng.

**Bảng 1: kết quả chính** (tỉ lệ ĐÚNG)

| Cấu hình | Ngữ cảnh | Test 400 | Sạch 316 | Multi-hop eval 120 |
|---|---|---|---|---|
| B0 | không có | 0,313 | 0,339 | 0,108 |
| B1 | 5 đoạn, không rerank | 0,790 | 0,864 | 0,200 |
| B2 | 5 đoạn, có rerank | 0,815 | 0,892 | 0,242 |
| A1 | claim | 0,723 | 0,778 | 0,242 |
| A2 | đồ thị, tóm tắt phẳng | 0,650 | 0,690 | 0,208 |
| Full (CLAIMS) | đồ thị, tóm tắt theo tầng | 0,620 | 0,687 | 0,183 |
| Full-q | như Full, chọn claim gốc theo điểm câu hỏi | 0,675 | 0,725 | 0,183 |
| H | Full + đoạn hạng 1 | 0,798 | 0,864 | 0,275 |
| **Mention-Hop (Ours)** | B2 + 3 đoạn | 0,818 | 0,870 | **0,467** |
| *Đủ đoạn hai bài:* B2g / Fullg | thô / tóm tắt | – | – | 0,708 / 0,358 |
| *Gold* | đoạn chứa đáp án | 0,888 | 0,943 | 0,750 |

Ghi chú dưới bảng: Ours so với B2 sinh lại cùng lượt (test 0,818, sạch 0,889, eval 0,242). Trên tập sạch Ours **thấp hơn** B2, phải để nguyên. Không in đậm số không khác biệt có ý nghĩa: ô test của Ours chỉ ngang B2, nên chỉ in đậm ô 0,467.

**Bảng 2: khoảng cách chia theo sufficiency**

| Đoạn thô → tóm tắt | Test: số câu | Đóng góp (điểm) | Multi-hop: số câu | Đóng góp (điểm) |
|---|---|---|---|---|
| đủ → **không đủ** | 113 | **−12,5** | 75 | **−30,0** |
| đủ → đủ | 266 | −5,5 | 41 | −3,3 |
| không đủ → không đủ | 16 | −1,2 | 4 | −1,7 |
| không đủ → đủ | 5 | −0,2 | 0 | 0 |
| **Tổng** | 400 | **−19,5** | 120 | **−35,0** |

Các dòng đã làm tròn nên cộng lại có thể lệch 0,1.

---

## 6. Phản biện dễ gặp và câu trả lời

| Câu hỏi | Trả lời |
|---|---|
| "Thua do cài lại sai?" | Không loại trừ hoàn toàn. Điều giảm bớt nghi ngờ: ở phần lớn câu một bước, claim chứa đáp án được tách và vào top-10 (301/375: 136 làm gốc, 165 bị loại khỏi gốc theo đúng luật láng giềng của bài gốc), và 63% mức giảm P(đủ) xảy ra sau bước tách claim (17,0 trong 27,0 điểm). Phần 37% ở bước tách claim thì có thể do prompt hoặc model của nhóm. Đưa vào Limitations |
| "Ngữ cảnh ngắn thì tóm tắt làm gì?" | Đúng, và đó là kết luận về phạm vi. L2 và L12 cho thấy có hai bài, hoặc ép ngân sách, thì cũng không đảo chiều |
| "LLM chấm LLM?" | Có người kiểm cả hai bộ chấm trên test, và tỉ lệ mất được hiệu chỉnh theo người; model chấm khác họ model trả lời; bộ chấm sufficiency không thấy câu trả lời |
| "Sufficiency dùng cùng đáp án mẫu với judge, có vòng tròn không?" | Hai nhãn cùng dùng đáp án mẫu nên không hoàn toàn độc lập; nhưng một nhãn chấm ngữ cảnh, một nhãn chấm câu trả lời, và L9 cho thấy chúng không trùng nhau |
| "KEEP-Bench đã làm rồi?" | Họ chứng minh bộ nén riêng lẻ làm rơi bằng chứng. Nhóm chỉ ra **chỗ rơi** trong một pipeline đồ thị đã công bố, trên câu hỏi tiếng Việt, và phần khoảng cách độ đúng đi cùng chỗ rơi đó |
| "Lỗi do nhiều tầng hay do tóm tắt?" | Tóm tắt nhiều tầng và phẳng mất gần như nhau (L16). Vì vậy không quy lỗi cho việc chia tầng, chỉ nói nó không giúp giữ bằng chứng |
| "Tóm tắt bị cắt vì giới hạn token?" | Không: câu có và không có bản cụt còn đủ như nhau (mục 3) |
| "Đổi model đọc thì sao?" | Khoảng cách độ đúng có thể đổi. P(đủ) thì không, vì chấm trên ngữ cảnh trước khi model trả lời |
| "Multi-hop dễ cho Mention-Hop?" | Đúng, đã nêu ở 6.4 và Limitations |
| "Đóng góp là kết quả âm?" | Là chẩn đoán có định lượng, chỉ ra bước hỏng và cách đo |

---

## 7. Việc cần làm

| Mã | Việc | Bắt buộc | Vì sao |
|---|---|---|---|
| W1 | **Xong 21/12.** Tuấn duyệt hướng C, tên bài, và câu một dòng ở 1.1 | Có | Đổi trục sau khi viết rất tốn |
| W2 | **Xong 21/12.** Đọc phần thân 6 bài: KEEP-Bench, Joren, Zarrinkia, Panthi, Gong, Caruzzo | Có | Bảo đảm mô tả đúng việc họ làm; chữ "first" đã bỏ |
| W3 | **Xong 21/12:** kappa 0,75 (mục 11); W3b xác nhận 27/40 (mục 12). Người thứ hai (chưa xem nhãn) chấm 40 mục sufficiency lấy từ **test**, 10 mục mỗi cấu hình B2, A1, A2, Full | Nên | Trước đó bộ chấm chỉ được kiểm trên dev; đây là chỗ yếu nhất của luận điểm chính |
| W4 | Vẽ Hình 1, Hình 2 | Có | – |
| W5 | Viết báo cáo theo mục 4, kiểm 4 trang | Có | Hạn nộp 07/01/2027 |
| W6 | Lấy BibTeX từ nguồn chính thức cho các bài ở mục 8 | Có | Không gõ BibTeX từ trí nhớ |

Thực nghiệm bổ sung: `docs/giai_doan_6/README.md`. Viết báo cáo sau khi khóa kết quả ở đó (31/12).

## 8. Tài liệu cần trích dẫn

Đã đối chiếu tên bài và mã với arXiv hoặc ACL Anthology ngày 21/12; nơi đăng lấy từ trang arXiv nếu có ghi.

- **Đề tài và dữ liệu:** Guan et al., ACL 2026 (`2026.acl-long.743`); Tran et al., ACL SRW 2024 (`2024.acl-srw.31`).
- **Tóm tắt, đồ thị:** RAPTOR (2401.18059); GraphRAG (2404.16130); RAG vs. GraphRAG (2502.11371); When to use Graphs in RAG (2506.05690); Unbiased Evaluation for GraphRAG (2506.06331).
- **Nén, sufficiency:** KEEP-Bench (2610.26827); RECOMP (2310.04408); 2411.06037; 2503.19114; 2603.14045; 2606.21807; 2611.25151; 2609.37469.
- **Y khoa:** 2606.04127; 2607.09349; ViHERMES (2602.07361).
- **Truy xuất nhiều bước:** IRCoT (2212.10509); MuSiQue (2108.00573).
- **Công cụ:** Qwen2.5 (2412.15115); bge-m3 (2402.03216); vLLM (2309.06180); LLM-as-a-judge (2306.05685).
- **Còn phải tra nguồn chính thức:** SiReRAG, HippoRAG, BM25, RRF, bge-reranker-v2-m3, ROUGE, BLEU, BERTScore, Cohen's kappa, McNemar, Holm, trang model Gemini 3.5 Flash-Lite và Claude Opus 5.5.

## 9. Đối chiếu yêu cầu giảng viên

| Yêu cầu | Ở đâu |
|---|---|
| Phát biểu, phạm vi, vào / ra, ví dụ, hình | Mục 2, Hình 1 |
| Dữ liệu, chất lượng dữ liệu, tiếng Việt (điểm cộng) | Mục 5 |
| Ít nhất một baseline | B0, B1, B2 |
| Khác biệt so với bài tham khảo | Mục 4 |
| Phân tích định lượng, ablation | 6.1–6.4 (A1, A2, H là ablation, có cả tỉ lệ ĐÚNG và P(đủ)) |
| Phân tích định tính, trường hợp khó | 6.3, 6.5 |
| LLM-as-a-judge có quy trình rõ | Mục 5, Appendix F |
| Hướng phát triển bám kết quả | Mục 7 |
| Phương pháp đề xuất; link Drive | Mục 8; mục 9 |
| ACL Short Paper, tiếng Anh, tối đa 4 trang | Ngân sách ở mục 4 |

**Tái lập số mới của giai đoạn này:** `python -m scripts.analyze_depth`.

---

## 10. Kiểm bổ sung: bằng chứng mất ở bước nào (ghi TRƯỚC khi chạy, 21/12)

**Vì sao cần:** tên bài và câu một dòng quy mất mát cho tóm tắt nhiều tầng, nhưng tỉ lệ ĐÚNG đã giảm 9,2 điểm ở bước B2 → A1 (thay đoạn bằng claim), 7,3 ở A1 → A2, và chỉ 3,0 ở A2 → Full (không có ý nghĩa). Nhãn sufficiency mới có cho B2 và Full.

**Làm gì:** chấm ngữ cảnh A1 và A2 trên test 400 bằng đúng bộ chấm `suff-v2`, không đổi prompt hay luật (`--set steps`). Nhãn B2 và Full giữ nguyên, không chấm lại.

**Loại:** khám phá, sau khi đã thấy nhãn B2, Full và tỉ lệ ĐÚNG của mọi cấu hình. Báo P(đủ) và McNemar cho ba bước B2 → A1 → A2 → Full, p Holm trong nhóm 3. Kết quả nào cũng báo.

**Cách đọc, chốt trước:**
- Phần lớn mức giảm nằm ở A1 → A2 và A2 → Full: giữ tên bài và luận điểm.
- Phần lớn nằm ở B2 → A1: lỗi chính là tách claim, phải đổi tên bài và mạch truyện.
- Giảm ở A1 → A2, không giảm thêm ở A2 → Full: lỗi là **tóm tắt**, không đặc thù cho cấu trúc **nhiều tầng**; phải viết đúng như vậy.

### Kết quả (21/12, chạy một lần, 800 mục có đủ nhãn)

| Bước | P(đủ) trước → sau | Δ | Mất / được | p Holm | Phần của tổng mức giảm |
|---|---|---|---|---|---|
| B2 → A1, đoạn thành claim | 0,948 → 0,848 | −0,100 | 43 / 3 | < 0,0001 | 37% |
| A1 → A2, chọn gốc và tóm tắt phẳng | 0,848 → 0,708 | −0,140 | 67 / 11 | < 0,0001 | 52% |
| A2 → Full, tóm tắt nhiều tầng | 0,708 → 0,678 | −0,030 | 43 / 31 | 0,20 | 11% |

Trúng cách đọc thứ ba: giảm ở A1 → A2, không giảm thêm có ý nghĩa ở A2 → Full. Hệ quả: giữ hướng và tên bài, **bỏ** mọi câu quy lỗi cho cấu trúc nhiều tầng, và nêu thêm phần mất ở bước tách claim. "Không có ý nghĩa" không chứng minh hai cách tóm tắt ngang nhau. Bộ chấm chưa được người kiểm trên A1 và A2.

---

## 11. Kiểm bộ chấm trên test bằng người thứ hai (W3, ghi TRƯỚC khi chấm, 21/12)

- **File gửi người chấm:** `outputs/human_check/suff_test.xlsx` (sheet 1 để chấm, sheet 2 là hướng dẫn). Chỉ gửi file này. Nhãn máy ở `suff_key_test.json`, không gửi.
- **Người chấm:** chưa chấm vòng 1, 2 và chưa xem nhãn máy, nên không phải Tuấn.
- **Mẫu:** 40 câu hỏi khác nhau từ test, seed 42; B2, A1, A2, Full mỗi cấu hình 5 `DU` + 5 `KHONG_DU` theo máy. Đã bỏ các câu nêu trong tài liệu GĐ5, GĐ6 lúc tạo mẫu. Không có câu multi-hop.
- **Ngưỡng:** kappa chung ở `du` ≥ 0,6, như GĐ5. Theo từng cấu hình (10 mục) chỉ mô tả.
- **Dưới ngưỡng:** không sửa prompt, không chấm lại. Báo cáo nêu kappa này, và mọi kết quả sufficiency trên test hạ xuống mức mô tả.
- **Mẫu cân bằng nhãn** nên tỉ lệ đồng ý không phải tỉ lệ đồng ý trên toàn tập test (B2 thật có 5% `KHONG_DU`). Báo cáo phải nói rõ.
- **Tính điểm:** lưu file đã chấm vào `outputs/human_check/da_cham/suff_test.xlsx`, chạy `python -m scripts.check_sufficiency score test`. **Không chạy lại `make test`**: danh sách câu bị loại đọc từ tài liệu, tài liệu đổi thì mẫu có thể đổi.

### Kết quả W3 (21/12)

| Nhóm | n | Đồng ý | Kappa |
|---|---|---|---|
| Tất cả | 40 | 0,875 | **0,750**, KTC 95% [0,54, 0,95], đạt ngưỡng 0,6 |
| B2 / A1 / A2 / Full (mô tả) | 10 mỗi cấu hình | 0,9 / 1,0 / 0,9 / **0,7** | 0,8 / 1,0 / 0,8 / **0,4** |

**Lệch một chiều:** cả 5 mục lệch đều là máy `KHONG_DU`, người `DU`; không mục nào ngược lại. Ba mục ở Full, một ở A2, một ở B2. Khi máy nói `DU`, người đồng ý 20/20.

**Ảnh hưởng tới kết luận chính (phân tích thêm sau khi thấy kết quả):** máy khắt khe hơn với Full thì 30% câu bị mất bằng chứng (L3) và mức giảm ở L16 có thể bị **phóng đại**. Nếu lấy nguyên tỉ lệ người đảo nhãn trong mẫu (Full 3/5), P(đủ) của Full là 0,87 chứ không phải 0,68, và B2 − Full còn khoảng 0,08 [−0,24, 0,33]. Mỗi ô chỉ có 5 mục nên khoảng này quá rộng để kết luận theo hướng nào. Gộp thêm vòng 2 trên dev: B2 − Full 0,19 [0,03, 0,36].

**Không bị ảnh hưởng:** tỉ lệ ĐÚNG 0,815 → 0,620 (judge riêng, kappa 0,83).

**Nguồn nhãn:** Tuấn xác nhận 21/12: mọi vòng chấm đều 100% do người chấm, chấm độc lập.

---

## 12. Chấm tay thêm các câu bị mất bằng chứng (W3b, ghi TRƯỚC khi chấm, 21/12)

**Lý do:** ở mục 11, người chấm đảo 3/5 nhãn `KHONG_DU` của Full. L3 dựa đúng vào các nhãn này, nên phải đo riêng.

- **File gửi người chấm:** `outputs/human_check/suff_lost.xlsx`. Không gửi `suff_key_lost.json`, không nói trước tỉ lệ nhãn.
- **Mẫu:** 52 câu test, chỉ ngữ cảnh Full, seed 42, không trùng ba mẫu trước và không có trong tài liệu GĐ5, GĐ6. 40 câu bộ chấm nói B2 đủ, Full không đủ (trong 113 câu như vậy); 12 câu cả hai đều đủ, trộn vào để người chấm không đoán được.
- **Người chấm:** tự đọc, không dùng AI hay script; ghi tên và giờ bắt đầu, kết thúc trong sheet 2. Không phải Tuấn (đã biết tỉ lệ nhãn). Tiêu chí giữ nguyên như vòng 2 và mục 11.
- **Số chính:** tỉ lệ người xác nhận `KHONG_DU` trên 40 câu, KTC 95% Wilson. Không dùng kappa vì mẫu cố ý lệch nhãn.
- **Đạt** nếu cận dưới > 0,5 (từ 27/40): giữ L3, báo số câu mất đã hiệu chỉnh = 113 × tỉ lệ xác nhận, kèm khoảng tin cậy, cạnh số gốc của máy.
- **Không đạt:** L3 và L16 hạ xuống mức mô tả, và tên bài phải xem lại. Luận điểm về tỉ lệ ĐÚNG không đổi.
- Chỉ chấm một lần, không sửa prompt, không lấy thêm mẫu; kết quả nào cũng báo. 12 câu đủ chỉ mô tả.
- **Giới hạn:** mẫu này không kiểm lại nhãn đủ của B2 (các vòng trước người đồng ý 25/25), và không đo được câu bị mất mà máy bỏ sót.
- **Tính điểm:** lưu vào `outputs/human_check/da_cham/suff_lost.xlsx`, chạy `python -m scripts.check_sufficiency score lost`. Không chạy lại `make lost`.

### Kết quả W3b (21/12)

| Máy nói | Người xác nhận | KTC 95% Wilson |
|---|---|---|
| `KHONG_DU` (câu bị mất) | **27/40 = 0,675** | [0,520, 0,799] |
| `DU` | 11/12 = 0,917 | [0,646, 0,985] |

- **Đạt, vừa đúng mức tối thiểu 27/40.** Giữ L3. Số câu mất hiệu chỉnh: 113 × 0,675 = **76** [59, 90], tức **20%** [16%, 24%] của 379 ngữ cảnh đủ, thay cho 30% của máy. Báo cả hai số.
- **Không vững ở sát ngưỡng:** 5 câu người chấm ghi "phân vân" (4 `DU`, 1 `KHONG_DU`). Đổi hết về một phía thì kết quả là 26/40 (không đạt) tới 31/40.
- **13 câu người đổi thành `DU`:** phần lớn do đáp án mẫu quá chung hoặc máy đòi đúng từng chữ (ví dụ "viên nén" mà không có chữ "đường uống").
- **Khớp với độ đúng (mô tả, tính sau):** ở 27 câu người nói mất, B2 đúng 25, Full đúng 8. Ở 13 câu người nói còn đủ, cả hai đều đúng 9. Toàn bộ chênh lệch của mẫu nằm ở các câu người xác nhận là mất; phần đóng góp hiệu chỉnh cho L4 là khoảng 12,0 điểm [7,8, 16,2] trong 19,5.
- **Chưa hiệu chỉnh được:** multi-hop (65%) và mức mất từng bước ở L16 vẫn là số của máy, có thể cũng bị phóng đại. Trong báo cáo phải ghi rõ "theo bộ chấm tự động".

### Lỗi lệch câu của bộ chấm (phát hiện 21/12)

Khi chấm theo lô, Gemini có lúc gán ý chính của câu này cho câu khác. Dò bằng độ trùng từ giữa ý chính và câu hỏi, đáp án, rồi đọc lại mục nghi ngờ, trên test thấy 4 mục ở A2 (`disease_8842`, `drug_7819`, `medicine_9073`, `drug_704`) và 2 ở Full (`disease_8842`, `medicine_35`). Bỏ cả 5 câu (còn 395): P(đủ) 0,947 → 0,846 → 0,706 → 0,676; B2 → Full 112/5; A2 → Full p 0,19 trước Holm. **Kết luận không đổi.** Trong mẫu W3b, bỏ `medicine_35` thì còn 27/39. Multi-hop có thêm 2 mục B2g đã đọc lại và đúng là lệch (`mhf_156` dev, `mhf_131` eval); `mhf_131` là 1 trong 120 câu eval, không đổi được kết luận 75/0. Không chấm lại, giữ số gốc; báo cáo nêu ở Limitations.
