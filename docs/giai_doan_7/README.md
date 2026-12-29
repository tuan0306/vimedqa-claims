# Giai đoạn 7: Hướng đi và dàn ý chi tiết của báo cáo

**Trạng thái:** bản 9 (28/12/2026), soát lại logic, tính mới và độ dài; không đổi hướng, không thêm thực nghiệm. Tuấn duyệt 28/12; sau đó đổi ca Hình 1 và câu mở Introduction (lý do ở mục 5). Tên bài giữ như bản Tuấn duyệt 21/12. Chưa viết báo cáo; chỉ bắt đầu khi Tuấn bảo.

**Đọc nhanh:** mục 1 (hướng đi), mục 4 (dàn ý từng phần), mục 9 (đối chiếu yêu cầu giảng viên), mục 7 (việc còn lại). Mục 10–12 là nhật ký kiểm cũ, chỉ để tra nguồn.

**Đổi so với bản 8 (bản 9).** Các số ở Bảng 1, Hình 2, Abstract và mục 6 đã tính lại từ file nhãn thô bằng code riêng, đều khớp. Bốn số chỉ đối chiếu với bản in cũ, không tính lại: khoảng 90 lời gọi LLM, 5 điểm sau hiệu chỉnh (L28), 114 / 112 / 46 bài ẩn, phân loại 152 lỗi. Các bản cũ sai ở cách trình bày, không sai số.

| Chỗ | Bản 8 | Bản 9 |
|---|---|---|
| Số chính 83,5 / 82,2 / 61,5 | Chỉ có trong chữ; Bảng 1 ghi test và 200 câu mới, cộng lại không ra | Có cột 600 câu trong Bảng 1 |
| Tên bài nói "sufficient" | Bảng 1 không có cột nào về sufficiency | Có cột P(đủ), 600 câu |
| Passages trên test | 0,815 / 0,810 / 0,818, và khoảng cách 19,5 cạnh 22,0 | Một bản duy nhất 0,810; số người xác nhận tính lại là 11,0 trong 19,0 điểm (L40) |
| "Passages" ở tập hai bài | Cùng tên cho 0,242 và 0,708 | Tách tên: *real retrieval* và *gold-pair* |
| Giới hạn độ dài L | min(FlatSum, CLAIMS) cho mọi tập | Sai với 464 câu và ViHERMES (không chạy FlatSum): sửa thành bản tóm tắt ngắn nhất đã sinh |
| Cấu hình *Cut* | "không gọi LLM để dựng ngữ cảnh" | Không đúng hẳn (claim do LLM tách): sửa thành "không viết lại" |
| Tiêu đề 6.1 | *Cutting beats summarizing* | Trái với kết quả hạng 2–5: đổi thành *Raw passages beat summaries* |
| Phần hơn chỉ ở hạng 2 | Appendix | Một mệnh đề trong 6.1 |
| "Đóng góp" và "chênh trong nhóm" | Lẫn nhau ở 6.2 | Ghi rõ từng loại |
| Quy tắc "thiếu thì lấy thêm" | Ngầm cần bộ phát hiện thiếu, nhóm không có | Mention-Hop chạy cho mọi câu |
| Ca CLAIMS làm tốt | Không có, dù giảng viên đòi "trường hợp mô hình làm tốt" | Thêm `medicine_5992` (L39) |
| ROUGE-L, chi phí LLM | Có số, không câu nào trong mục 6 nhắc | Một mệnh đề mỗi thứ ở 6.1 |
| NoRerank, CLAIMS+Top1 | Có trong Bảng 1, không được định nghĩa trong báo cáo | Định nghĩa ở chú thích bảng |
| Tính mới | Thiếu Jonah (7/2026), Wang và Sokolov (12/2026) | Thêm; hạ mức nói về Mention-Hop; "sổ cái bằng chứng" lên Abstract và đóng góp 1 |
| Ngân sách | 1.820 từ, đo bằng chữ độn | 2.050 từ, đo bằng bản nháp thử thật |

**Đổi so với bản 7 (bản 8).** Nguồn: `docs/giai_doan_6(3)/README.md`, mục 11.

| Chỗ | Bản 7 | Bản 8 |
|---|---|---|
| Prompt tóm tắt không có câu hỏi | Nêu là khả năng, chưa thử (L33) | Đã thử, đặt trước: không giúp CLAIMS (+0,5 điểm), PassagesCut-Q vẫn hơn 16,7 điểm (L36). Thêm vào Abstract, 6.1, 6.3, Bảng 1; bỏ khỏi hướng phát triển |
| Khi đoạn đúng không đứng đầu | 100 câu, khám phá (L27) | 464 câu mới, đặt trước (L38): Passages vẫn hơn CLAIMS 7,3 điểm; PassagesCut thì **không** hơn. Quy tắc "cắt theo hạng" gắn chặt với điều kiện hạng 1 |
| Số câu mất bằng chứng do người xác nhận | Suy từ mẫu: 76 [59, 90] | Đã kiểm cả 113 câu: 85 (75%); 11,3 trong 19,5 điểm trên test (bản 9 đổi thành 11,0 trong 19,0) |
| "Hai phần ba khoảng cách" | Abstract, đóng góp, tiêu đề 6.2 | Đổi thành **"phần lớn"** (*most of*): máy 66% trên 600 câu, người xác nhận 58% trên test. Số cụ thể ở 6.2 |
| Bảng 1 | 7 cột số, `\footnotesize`, bóp khoảng cách | 4 cột số, cỡ chữ và khoảng cách mặc định; các cột kia xuống Appendix. Thêm hàng CLAIMS+Q |
| Ngân sách | 1.875 từ | 1.820 từ, vì bảng cỡ chữ mặc định cao hơn (dàn thử cuối mục 4) |

**Đổi so với bản 6 (bản 7).** Bảng 1, Hình 2, bảng phân rã và các luận điểm chính (L1–L4, L8, L10, L13, L17–L22, L28, L30–L32) tính lại từ file thô bằng code riêng, đều khớp; các số còn lại chỉ đối chiếu với bản in. Không số nào phải sửa, chỉ đổi cách nói và bổ sung.

| Chỗ | Bản 6 | Bản 7 |
|---|---|---|
| Bước tóm tắt không thấy câu hỏi | Không nhắc | Nêu ở mục 4 và 6.3: Prompt 5 của bài gốc (và của nhóm) không có câu hỏi (L33) |
| Mention-Hop chỉ so với 5 đoạn | Thiếu đối chứng "thêm đoạn thường" | Passages-10 chỉ đạt 0,308, kém Mention-Hop 15,8 điểm dù dài hơn (L34) |
| Lỗi judge ở phiếu P2 | Chỉ hiệu chỉnh số 13,1 | Kiểm cả câu kết chính: với giả định rất bất lợi cho nhóm, vẫn còn 11,5 điểm (L35) |
| Câu định vị | "một phần ba khoảng cách không do mất bằng chứng" | Bỏ: trái với quyết định sau P2, vì phần này nhỏ lại nhiều khi hiệu chỉnh theo người |
| Định nghĩa "đủ" | Thiếu một điều kiện của bộ chấm | Thêm: không có câu nói ngược về chính đối tượng đó |
| Tính mới | Thiếu Laitenberger et al. (DOS RAG) | Thêm: họ đã cho thấy đoạn gốc hơn RAPTOR ở cùng ngân sách token |
| Passages trên test có ba số (0,810; 0,815; 0,818) | Giải thích một phần | Một câu dưới Bảng 1 nói rõ cả ba |
| `drug_9595` | "tóm tắt cấm dùng" | Đúng hơn: bản tóm tắt tự mâu thuẫn, vừa cho dùng vừa không khuyến nghị |

**Đổi so với bản 5 (bản 6)**

| Chỗ | Bản 5 | Bản 6 |
|---|---|---|
| Cỡ model viết | Chỉ 7–8B, để ngỏ phản biện "model nhỏ nên tóm tắt kém" | Đã thử Qwen2.5-14B viết (L31, L32): khoảng cách hẹp lại nhưng còn 15,0 điểm so với PassagesCut. Thêm vào Abstract, 1.1, 6.1, Conclusion, Bảng 1 |
| "Hai phần ba khoảng cách là câu mất bằng chứng" | Nói chung | Ghi rõ là với model viết 7B, 600 câu. Với 14B, 200 câu: 9,0 trong 16,5 điểm |
| Model lớn giúp ở đâu | Chưa biết | Giữ được nhiều bằng chứng hơn; phần thua khi bằng chứng vẫn đủ gần như không đổi (6.2, mô tả) |
| Độ dài | 1.890 từ | 1.875 từ: thêm chữ cho 6.1, 6.2 và Abstract, bớt ở mục 3, 4, 6.5, 7. Dàn thử lại vẫn vừa 4 trang (cuối mục 4) |
| Limitations | "LLM trả lời cỡ 7–8B" | "model viết và model trả lời không quá 14B" |
| Ross et al. | Chưa nhắc cỡ model viết | Thêm: 12B là cỡ nhỏ nhất ngang bản 27B, ở kiểu trích đoạn theo câu hỏi (mục 2) |

**Đổi so với bản 4 (bản 5)**

| Chỗ | Bản 4 | Bản 5 |
|---|---|---|
| Phép so với bài gốc | Chỉ nhắc hàng "Claim" ở Bảng 13 | Bảng 13 còn có hàng "HyDE" là **đoạn thô** cùng truy vấn. Kết quả của nhóm ngược cả hai hàng, phải nói thẳng và bàn vì sao (1.3, 6.1) |
| "Không độ đo nào hỏi bằng chứng còn không" | Sai: bài gốc đo *key claim retention* ở bước tách claim | Thu hẹp: không đo ở bước **tóm tắt** |
| Tính mới | Thiếu hai bài rất gần: Ross et al. 5/2026 và An 7/2026 | Thêm, và viết lại phần được nói là mới (mục 2) |
| Vì sao thua | Chỉ nói mất bằng chứng | Thêm L28: **đủ bằng chứng rồi, cùng giới hạn độ dài, tóm tắt vẫn thua 13,1 điểm theo nhãn máy, khoảng 5 điểm sau khi người chấm đối chiếu** |
| Đối chứng cắt ngắn | Coi như luôn thắng | Chỉ chắc khi đoạn đúng đứng hạng 1 (L27). Phản biện bằng multi-hop đã bỏ vì hai đoạn vàng luôn được đặt đầu |
| Khuyến nghị kèm đoạn thô vào tóm tắt | Có | Bỏ: ngang đoạn thô cắt ngắn mà dài hơn (L13) |
| Ví dụ "rời rạc" | `mhf_017` | `mhf_127` (bộ chấm ghi `mhf_017` là đủ) |
| Độ dài | 2.560 từ, dàn thử ra hơn 5 trang | Khoảng 1.890 từ, một bảng (mục 4) |
| Tên cấu hình | B2, A1cut, TreeCut… | Tên đọc là hiểu (1.6) |

---

## 1. Hướng đi

### 1.1 Một câu

> Trên cùng các đoạn truy xuất, thay đoạn thô bằng tóm tắt nhiều tầng của CLAIMS làm tỉ lệ đúng giảm 0,835 → 0,615 (600 câu), còn chỉ **cắt ngắn đoạn thô** xuống không dài hơn bản tóm tắt thì giữ được 0,822. Phần lớn khoảng cách nằm ở các câu bị mất bằng chứng. Thay model viết 7B bằng 14B thu hẹp khoảng cách nhưng không xóa được; cho người viết thấy câu hỏi thì không thu hẹp.

**Tên đề xuất:** *Sufficient In, Insufficient Out: Auditing Multi-Level Summarization on Local Knowledge Graphs for Vietnamese Medical Question Answering*

Tên giữ đủ từ khóa của đề tài LM03, và nói **thứ được kiểm toán**, không nói cấu trúc nhiều tầng là thủ phạm.

### 1.2 Vì sao chọn hướng này

| Hướng | Bằng chứng | Kết luận |
|---|---|---|
| A. "Nhóm cải tiến CLAIMS" | Mạnh trên multi-hop, 0 trên câu một bước; bước nhảy không dùng đồ thị | Không làm trục chính; tóm tắt ở mục 8 của báo cáo |
| B. "CLAIMS thua RAG thường trên tiếng Việt" | Mạnh | Loại: chỉ là một con số, đã có RAG vs. GraphRAG |
| **C. Kiểm toán: bằng chứng mất ở đâu, bao nhiêu, và còn gì khác** | Mạnh, có nhãn người kiểm | **Chọn** |
| D. "Tóm tắt gây hại hơn không có ngữ cảnh" | Bị bác (H2) | Không dùng; báo H2 bị bác |

### 1.3 Điểm làm người đọc chú ý

**(1) Kiểm một lời hứa mà bài gốc không đo.** Phụ lục A.5 của CLAIMS viết tóm tắt theo tầng *"is capable of capturing all the information in the local connected component"*; Prompt 5 ra lệnh *"ensuring NO important information is lost"*. Ở bước **tách claim**, bài gốc có đo *key claim retention* và mọi cách đều đạt 1,00 (Bảng 4). Ở bước **tóm tắt**, bài chỉ đo faithfulness 0,96, relevancy 0,84, source diversity 0,96 (Bảng 6): điều được viết ra có đúng, có liên quan, có nhiều nguồn không. Không độ đo nào ở bước này hỏi "điều cần để trả lời có còn không". Chấm tay 123 đồ thị của họ cũng vậy: đi từ bản tóm tắt ngược về đồ thị, và từ claim ngược về nguồn.

**(2) Trả lời một chẩn đoán họ để ngỏ.** Bài gốc thấy các ca sai có *"knowledge gaps in generated contexts"* (mục 4.7) và giải thích bằng đồ thị thưa hoặc truy xuất trượt (phụ lục C, D). Họ không kiểm đoạn nguồn có chứa điều bị thiếu hay không. Nhóm kiểm: trên test, 94,8% ngữ cảnh đoạn thô đủ bằng chứng, sau tóm tắt còn 67,8%.

**(3) Đủ bằng chứng vẫn chưa đủ.** Ross et al. (5/2026) kết luận giữ được đáp án là yếu tố chính quyết định độ đúng. Trong pipeline nhiều bước, hai thứ này không luôn đi cùng nhau. Ở 375 câu mà cả đoạn cắt ngắn lẫn tóm tắt đều đủ, tỉ lệ đúng vẫn là 0,915 so với 0,784 theo nhãn máy; sau khi người chấm đối chiếu còn khoảng 5 điểm (L28). Ngược lại, bước rút ngắn danh sách claim làm mất bằng chứng mà độ đúng không đổi (L19).

**(4) Không chỉ là chuyện model nhỏ.** Trên 200 câu mới, đổi model viết từ 7B sang 14B đưa CLAIMS từ 0,605 lên 0,725 (p Holm 0,005), nhưng đoạn cắt ngắn cùng giới hạn vẫn đạt 0,875 (p Holm < 0,0001). Cả hai phép so đặt trước (L31).

**(5) Kết quả ngược với bài gốc, và có một cách giải thích đáng bàn.** Trung bình 8 tập không phải validation ở Bảng 13 của họ (nhóm tự tính, không trọng số): không ngữ cảnh 51,0; đoạn thô (HyDE) 52,1; claim 51,6; CLAIMS 62,8. Đoạn thô ở đó gần như không giúp model. Ở nhóm, đoạn thô đưa 0,313 lên 0,810. Cách hiểu: tóm tắt có chỗ để giúp khi model chưa dùng được đoạn thô, và chỉ còn làm mất khi đoạn thô đã dùng được. Đây là **khả năng**, nhóm không có thí nghiệm riêng.

**(6) Cho người viết thấy câu hỏi cũng không cứu được.** Prompt 5 của bài gốc yêu cầu giữ *mọi* thông tin quan trọng nhưng không đưa câu hỏi vào. Nhóm thử thêm câu hỏi vào mọi prompt tóm tắt, trên đúng claim, đồ thị và cây cũ (đặt trước, L36): độ đúng 0,615 → 0,620. Bằng chứng được giữ nhiều hơn một chút, nhưng model hay trả lời luôn trong bản tóm tắt và trả lời sai (L37, mô tả). Chỉ thử một prompt, viết một lần. Cùng chiều với Ross et al. (biểu diễn có dùng câu hỏi không hơn một cách hệ thống) và KEEP-Bench (prompt nén có câu hỏi vẫn mất bằng chứng).

Câu dùng trong Introduction: *"A summary can be faithful, relevant and source-diverse, and still omit the one sentence the question asks for."* Phải định nghĩa "faithful" là "không bịa" (nghĩa của CLAIMS), vì KEEP-Bench dùng chữ này theo nghĩa "giữ đủ bằng chứng".

**Không được viết** "tóm tắt của chúng tôi có faithfulness cao": nhóm chưa đo.

### 1.4 Mạch truyện: một cuốn sổ cái bằng chứng (*evidence ledger*)

Hình ảnh xuyên suốt: bằng chứng là số dư, mỗi thao tác là một lần rút. Báo cáo đọc sổ theo bốn bước.

1. **Số dư đầu và cuối:** cùng 5 đoạn, đoạn thô 0,835, tóm tắt 0,615, đoạn cắt ngắn 0,822 (đặt trước, L18). Lặp lại trên câu mới, model thứ hai, văn bản quy định y tế (L21), khi model viết là 14B (L31), và khi prompt tóm tắt có câu hỏi (L36).
2. **Từng lần rút:** sáu thao tác, mỗi thao tác hai cột: mất bao nhiêu ngữ cảnh đủ, mất bao nhiêu câu đúng (Hình 2).
3. **Phần không giải thích được bằng mất bằng chứng:** L28.
4. **Nạp thêm:** khi truy xuất thiếu, lấy thêm đoạn thô thì giúp (0,242 → 0,467), và bước đó không cần đồ thị (L10, L11).

### 1.5 Có ích cho ai

| Người đọc | Dùng được gì | Bằng chứng |
|---|---|---|
| Người xây hệ RAG | Quy tắc: vừa cửa sổ thì **giữ nguyên** đoạn thô; phải ngắn hơn thì **cắt theo hạng**, chỉ khi tin reranker xếp đúng đoạn lên đầu; câu hỏi có thể cần nhiều bài thì **lấy thêm** đoạn của bài được nhắc tên (chạy cho mọi câu được), đừng trông vào tóm tắt | L18, L27, L38, L10 |
| Người trả tiền GPU | CLAIMS khoảng 90 lời gọi LLM mỗi câu, cắt ngắn không thêm lời gọi nào | L15 |
| Người đánh giá GraphRAG | Báo sufficiency và một baseline cắt ngắn cạnh faithfulness; bộ chấm và phép kiểm ghép cặp dùng lại được | L3, L8, L28 |
| Người làm QA tiếng Việt | 180 câu multi-hop (120 câu eval có người kiểm), 200 câu mới, 464 câu có đoạn đúng ở hạng 2–5, nhãn lỗi của 500 câu ViMedAQA, code | Mục 5 của báo cáo |

### 1.6 Tên cấu hình

Báo cáo chỉ dùng tên ở cột đầu. Mã nội bộ để tra file.

| Tên trong báo cáo | Mã | Ngữ cảnh đưa cho LLM |
|---|---|---|
| NoContext | B0 | không có |
| NoRerank | B1 | 5 đoạn, không rerank |
| **Passages** | B2 | 5 đoạn có rerank |
| **PassagesCut** | B2cut | Passages cắt ngắn, không dài hơn bản tóm tắt |
| Claims | A1 | mọi claim tách từ 5 đoạn |
| ClaimsCut | A1cut | claim điểm cao nhất, cắt cùng giới hạn |
| GraphCut | TreeCut | chỉ claim nằm trong cây của đồ thị, cắt cùng giới hạn |
| LayerCut | LayerCut | như trên, xếp theo tầng thay vì theo điểm |
| FlatSum | A2 | LLM tóm tắt một lượt quanh mỗi gốc |
| **CLAIMS** | Full | tóm tắt từ tầng ngoài vào gốc |
| CLAIMS+Top1 | H | CLAIMS kèm đoạn hạng 1 |
| CLAIMS+Q | Full-cq | CLAIMS, mọi prompt tóm tắt có câu hỏi |
| PassagesCut-Q | B2cut-cq | Passages cắt không dài hơn CLAIMS+Q và FlatSum+Q |
| FlatSum+Q | A2-cq | FlatSum, prompt tóm tắt có câu hỏi (chỉ Appendix) |
| Mention-Hop | B2+hop | Passages thêm 3 đoạn của bài được nhắc tên |

---

## 2. Tính mới: được nói gì, không được nói gì

Bản 5 đọc lại bài gốc từ đầu tới hết phụ lục, đọc kĩ thân bài của Ross et al. và An. Các bài còn lại: đọc abstract và những đoạn chứa con số hoặc nhận định được dùng ở bảng dưới, trên bản toàn văn lấy ngày 26/12. Tìm web ngày 26/12 và tìm lại ngày 28/12 không thấy bài nào tách từng thao tác của một pipeline tóm tắt đồ thị, nhưng không vì thế mà viết "first". Lượt 28/12 thấy thêm ba bài gần (ba hàng đầu bảng dưới); mọi mã arXiv ở mục 8 đã tra lại trên arXiv, đúng tên bài và tác giả đầu.

**Câu định vị dùng trong báo cáo:** *"Prior work swaps one representation at a time and finds that lost evidence costs accuracy. We open a published multi-step graph pipeline, measure what each operation costs in evidence and in accuracy, and show that the two do not always move together."* Chỗ dựa chính là L19 (bằng chứng giảm, độ đúng không đổi); L28 chỉ là phụ.

**Ba điều nhóm được nói là phần mình thêm:**
1. Sổ cái từng thao tác **bên trong** một pipeline tóm tắt đồ thị đã công bố, gồm ba ngữ cảnh trung gian không viết lại (ClaimsCut, GraphCut, LayerCut) để tách riêng rút ngắn, chọn bằng đồ thị, xếp tầng, viết lại, chia tầng.
2. Chỗ sufficiency và độ đúng **không đi cùng nhau**: rõ ở L19 (đặt trước ở P(đủ)), gợi ý ở L28 (khoảng tin cậy sau hiệu chỉnh chạm 0). Tức giới hạn của cách giải thích "giữ được đáp án là đủ".
3. Kiểm trên câu hỏi mở tiếng Việt có người kiểm nhãn, kèm dữ liệu nhóm tự xây.

**Chỗ sáng tạo để người đọc nhớ:** hình ảnh *sổ cái bằng chứng* (số dư, lần rút, nạp thêm) xuyên suốt Abstract, đóng góp 1, Hình 2 và 6.3. Chữ "evidence ledger" đã có người dùng cho việc khác (2607.26512: truy vết claim khi viết bài), nên dùng như tên gọi mô tả, không nói là khái niệm mới.

| Bài | Họ làm | Quan hệ với nhóm |
|---|---|---|
| **Jonah et al., 7/2026 (2607.16604)**, *Controlled Evaluation of Graph and Multimodal Augmentation in RAG* | Cùng một đồ thị, dùng ở hai chỗ: chèn triple vào prompt thì không tăng độ đúng một cách nhất quán; dùng để lấy thêm đoạn qua thực thể nối thì tăng độ đủ bằng chứng (HotpotQA 0,22 → 0,46) và độ đúng ở tập thiếu bằng chứng, gần như không đổi ở tập đã đủ | **Gần nhất với 6.4.** Mẫu kết quả của Mention-Hop (giúp khi thiếu, không đổi khi đủ) đã có ở đây, nên không nhận là phát hiện mới. Phần thêm: nhóm không cần dựng đồ thị (khớp tên bài trong đoạn), và phần lõi của nhóm là các thao tác **tóm tắt**, họ không xét |
| **Sokolov, 12/2026 (2612.22551)**, *Testing Context Compression for Long AI Agent Runs* | Chấm riêng bằng chứng còn lại và câu trả lời, ở cùng mức nén, có cắt theo vị trí, có người soát judge | Vậy "đo hai cột ở cùng độ dài" **không phải** ý riêng của nhóm. Họ so từng bộ nén một lần, cho agent; không mở một pipeline nhiều bước. Trích nếu còn chỗ |
| **Wang, 12/2026 (2612.12984)**, *Biolab at TREC 2026 RAG Track* | Giữ nguyên truy xuất; câu trả lời viết từ claim được judge chọn hơn viết từ tài liệu thô, với cả hai model sinh (GPT-5.6 Terra, Gemma 4 31B) | **Ngược chiều** với bước tách claim của nhóm, phải nêu. Khác: câu trả lời dài, cả trang web, model lớn hơn nhiều, chấm theo cặp. Hợp với hướng thử tài liệu dài và model viết lớn hơn |
| **Ross et al., 5/2026 (2605.30790)**, *On the impact of retrieved content representations in RAG pipelines* | **Gần nhất.** Giữ nguyên truy xuất, so 14 cách biểu diễn tài liệu trên 2.391 câu NQ, 4 model đọc. Đo *answer retention* bằng LLM. Kết luận: retention là yếu tố chính quyết định độ đúng; dạng claim (mệnh đề) do model 27B và 70B viết giữ 98,6–98,8% và gần như ngang đoạn gốc | Họ áp **một** biến đổi mỗi lần, câu một bước tiếng Anh, không có đồ thị. Nhóm nối sáu thao tác trong một pipeline, và thấy phần không do retention. Ở nhóm, claim do model 7B tách làm giảm 9,3 điểm (600 câu); trên 200 câu mới là 10,5 điểm với 7B và 5,5 với 14B (p 0,08), nên một phần là do cỡ model. **Về cỡ model viết** (mục 4.2.4 và Hình 4 của họ): với kiểu trích đoạn theo câu hỏi, 12B là cỡ nhỏ nhất ngang bản 27B (77,6 và 77,5% ở model đọc Qwen 9B; 4B: 71%), và cả hai vẫn dưới đoạn gốc (81,3%). Cùng chiều với L31; chỉ trích cho kiểu biểu diễn đó, không nói 14B là "đủ lớn" cho mọi kiểu |
| **Laitenberger et al. (2506.03989, bản 1/2026)**, *Stronger Baselines for RAG with Long-Context LMs* | DOS RAG: lấy đoạn gốc, xếp theo thứ tự tài liệu. So ở cùng ngân sách token với RAPTOR và ReadAgent: hơn RAPTOR ở mọi ngân sách từ 0,5 đến 40 nghìn token đã xem (∞Bench, QuALITY) | Đã có trước nhóm: đoạn gốc hơn pipeline tóm tắt khi cùng độ dài. Vậy L18 **không phải** ý mới; phần thêm là mở từng bước để xem mất ở đâu, và đo bằng chứng. Phải trích ở mục 3 của báo cáo |
| **An, 7/2026 (2601.00821)**, *Fidelity Before Structure* | Bộ nhớ hội thoại: chỉ đổi thứ được lưu, đoạn nguyên văn hơn thông tin LLM trích 15,9 điểm (LoCoMo) và 22,0 điểm (LongMemEval); đồ thị 1 bước không bù được; để cả hai thì ngang đoạn nguyên văn | Cùng chiều với L18 và L13. Họ đo bước **trích**, không đo chuỗi tóm tắt theo tầng. "Nguyên văn hơn bản chế biến" **không phải** ý mới của nhóm |
| **Man et al., 10/2026 (2610.26827)**, KEEP-Bench | Chấm thẳng bản nén có giữ đủ bằng chứng không; 4.102 câu, 17 cấu hình nén. LLM dưới 10B giữ đủ ở dưới 30% số câu, dù prompt nén có câu hỏi | Họ thử từng bộ nén một lần, câu hỏi thiết kế để khó, 55% câu dùng thực thể hư cấu. Hai kết quả độc lập, cùng chiều |
| Joren et al., ICLR 2025 (2411.06037) | Khái niệm *sufficient context*: tồn tại một đáp án hợp lý, không cần đáp án mẫu | Khái niệm là của họ. Nhóm đòi đúng ý của đáp án mẫu nên gọi rõ là *answer-conditioned sufficiency* |
| Łajewska et al., Findings of EMNLP 2025 (2503.19114) | Khung đánh giá nén prompt, có đo *information preservation* | Đo bằng chứng sau khi nén đã có từ trước nhóm; họ không xét đồ thị hay tóm tắt theo tầng |
| **Nishida et al., TACL 2026** (`2026.tacl-1.29`) | Đổi từng mô-đun GraphRAG. Báo cáo theo mẫu cố định hơn GPT-4o-mini viết (56,7 so với 33,5 trên CDR-QA; 26,7 so với 26,5 trên DocRED-QA); bản LLM viết hay bỏ sót chi tiết | Họ đo đáp án và truy xuất, không đo bằng chứng còn lại sau từng thao tác. Cùng chiều với bước viết lại |
| NavTree, Jayraj et al., 2026 (2610.06902) | Dùng cây để tìm đường, chỉ trả đoạn gốc: hơn RAPTOR **trích rút** ở 1.024 và 2.000 token trên QuALITY (ở 256, 512 không khác); trên một phần nhỏ của tập, cũng hơn RAPTOR do gpt-4o tóm tắt từ 512 token, thua ở 256. Xét từng nút thì tóm tắt **trích rút** lại hơn (55,7% so với 50,4%, 115 câu) | So ở cùng ngân sách, và "cấu trúc để tìm, nguyên văn để đọc", đều không phải ý của nhóm |
| Gong et al., 2026 (2611.25151) | Dùng cây tóm tắt để chọn nút, rồi đưa **văn bản gốc** của nút cho model đọc | Cùng khuyến nghị như trên |
| Zarrinkia et al., 2026 (2603.14045) | Graph-RAG: 73–84% lỗi của model 8B xảy ra dù đáp án có trong ngữ cảnh | Ngữ cảnh của họ có cả đoạn thô. Khi tóm tắt **thay** đoạn thô, phần lớn khoảng cách nằm ở bằng chứng bị mất. Điểm đối thoại tốt |
| Panthi & Abdelfattah, 2026 (2606.21807) | Nén vừa cứu vừa làm hỏng câu trả lời, tùy model đọc (HotpotQA: cứu 19,1% mọi cặp, hỏng 35,7% cặp vốn đúng); trung bình có thể **tăng** | Phải nêu là kết quả ngược chiều. Ở nhóm: hỏng 104/326 = 31,9%, cứu 26/400 = 6,5% |
| Caruzzo et al., 2026 (2607.09349) | *Deceptive grounding*: gán bằng chứng của thuốc Y cho thuốc X mà vẫn qua phép kiểm faithfulness | `drug_2648`: tóm tắt gán triệu chứng quá liều của Ameflu cho Ampelop. Một ví dụ, không phải tỉ lệ |
| Nourbakhsh et al., BioNLP 2026 (2606.04127) | RAG y sinh hơn không truy xuất thường chỉ 1–2 điểm | Cùng chiều với hàng HyDE của CLAIMS; khác dữ liệu của nhóm (1.3, ý 5) |
| RAG vs. GraphRAG (2502.11371) | RAG hơn ở câu một bước, GraphRAG hơn ở câu multi-hop | Multi-hop của nhóm ngược chiều, nhưng khác câu hỏi: họ so cách **truy xuất**, nhóm giữ nguyên đoạn và so cách **biến đổi**. Họ cũng nhận xét tóm tắt cộng đồng làm rơi chi tiết |

Chen et al., 2026 (2609.37469, phát hiện thiếu bằng chứng trước khi sinh) và F-GraphRAG (`2026.findings-emnlp.2253`, đo sự kiện còn lại ở khâu truy xuất) chỉ trích nếu còn chỗ.

**Không dùng** "first", "novel", "breakthrough", "outperform" cho nhóm nói chung. Nêu con số và tập dữ liệu.

| Không viết | Viết thay |
|---|---|
| CLAIMS sai, hoặc kém nói chung | Trong thiết lập này, bản cài lại của nhóm không chuyển giao được |
| CLAIMS không so với đoạn thô | Có so (HyDE, MedRAG), nhưng cắt đoạn thô theo cửa sổ ngữ cảnh, không theo độ dài bản tóm tắt |
| Model viết lớn hơn giải quyết được vấn đề; hoặc cỡ model không ảnh hưởng | 14B thu hẹp khoảng cách từ 25,5 còn 15,0 điểm so với PassagesCut; chưa thử lớn hơn 14B |
| Một phần ba khoảng cách xảy ra dù bằng chứng còn nguyên | Phần "đều đủ" là 6,3 điểm theo máy; áp tỉ lệ hiệu chỉnh của L28 thì còn khoảng 1 điểm (ước thô, chỉ để nội bộ). Không dùng con số "một phần ba" |
| Mất bằng chứng **gây ra** phần lớn khoảng cách | Câu bị mất bằng chứng **chiếm** phần lớn: 14,5 trong 22,0 điểm theo bộ chấm tự động; trên test, câu người xác nhận chiếm 11,0 trong 19,0 (phép cộng, không phải nhân quả) |
| Đoạn cắt ngắn luôn tốt bằng đoạn đủ, hoặc luôn hơn CLAIMS | Đúng khi đoạn đúng ở hạng 1. Ở hạng 2–5 (464 câu mới, đặt trước) nó kém đoạn đủ 9,3 điểm và không hơn CLAIMS (L38) |
| Đoạn thô hơn CLAIMS dù bằng chứng ở hạng nào | Ở hạng 2–5 hơn 7,3 điểm, nhưng phần hơn nằm ở hạng 2; ở hạng 3–5 không thấy khác biệt (165 câu, mô tả) |
| Thêm câu hỏi vào prompt tóm tắt có hại, hoặc vô ích nói chung | Không thấy cải thiện với một prompt, model 7B viết (+0,5 [−4,0; +5,0]). Test và 200 câu mới lệch chiều nhau, nên không nói riêng tập nào |
| Cấu trúc nhiều tầng làm mất bằng chứng | Nhiều tầng không giữ bằng chứng tốt hơn phẳng: test 0,678 so với 0,708, p Holm 0,20; 600 câu 0,675 so với 0,723, mô tả |
| Đồ thị vô ích | Không phát hiện khác biệt giữa chọn bằng đồ thị và lấy theo điểm (−1,5 [−3,2; +0,5], p Holm 0,19) |
| Viết lại không mất gì | Không phát hiện được ở phép so đặt trước (P(đủ) −3,3, p Holm 0,16). Báo kèm số ngược hướng: ĐÚNG −6,3 (p 0,002), tập sạch −7,6 (p 0,002), đều là mô tả |
| Hai cấu hình "cùng độ dài" | "không dài hơn bản tóm tắt" |
| Độ sâu là nguyên nhân | Độ sâu **đi cùng** mất bằng chứng; khám phá |
| Tiếng Việt là lý do CLAIMS thua | Không có đối chứng tiếng Anh, không quy nguyên nhân |
| ViHERMES là "legal-medical" | *Vietnamese healthcare regulations* (cách gọi của bài họ) |

---

## 3. Luận điểm và bằng chứng

Mục này dùng mã nội bộ của cấu hình (bảng ở 1.6). Số ở giữa hai mức làm tròn lên (319/400 = 0,798); bản in và tài liệu GĐ3–GĐ5 có chỗ ghi 0,797, 0,677, 0,312, 0,887 do cách làm tròn của Python. "Đặt trước" = ghi phép so trước khi chạy tập đánh giá. "Khám phá" = làm sau khi đã thấy kết quả, p chưa hiệu chỉnh.

| # | Luận điểm | Số chính | Loại | Nguồn (`outputs/phan_tich/`) |
|---|---|---|---|---|
| L1 | Tóm tắt CLAIMS kém đoạn thô trên câu một bước | 0,815 → 0,620; Δ −0,195 [−0,247, −0,142]; p Holm < 0,0001; tập sạch −0,206 | Đặt trước | `analyze_test_1812` |
| L2 | Vẫn kém khi có đủ đoạn của cả hai bài | eval 120: 0,708 → 0,358 (180 câu: 0,722 → 0,372; 71/8; p < 0,001) | Khám phá | `analyze_multihop_1812` |
| L3 | Tóm tắt làm ngữ cảnh đủ thành không đủ | Test 0,948 → 0,678 (113/5); multi-hop 0,967 → 0,342 (75/0); cả hai p Holm < 0,0001. Tức **113/379 = 30%** và **75/116 = 65%** ngữ cảnh đủ bị hỏng, theo máy. **Người đã kiểm cả 113 câu trên test, xác nhận 85** = 85/379 = **22%** (GĐ6(3), 11.4; thay cho 27/40 và ước lượng 20% ở mục 12) | Đặt trước | `analyze_sufficiency_confirm_2112` |
| L4 | Nhóm câu bị mất bằng chứng chiếm phần lớn khoảng cách | Test 12,5/19,5 điểm (64%); multi-hop 30,0/35,0 (86%), theo máy. Câu người xác nhận trên test: **11,25/19,5 điểm (58%)** (thay cho ước lượng 12,0 ở mục 12) | Khám phá | như trên |
| L5 | Còn một phần không do mất bằng chứng | Cả hai đủ (266 câu): 0,853 → 0,771; Δ −0,083 [−0,143, −0,026]; p 0,008 | Khám phá | như trên |
| L6 | Càng xa gốc càng dễ mất | Multi-hop, P(còn đủ): gốc 0,88 (16 câu), tầng 1 0,70 (20), tầng 2+ 0,19 (26), ngoài cây 0,15 (54) | Khám phá | `analyze_depth_2112` |
| L7 | Câu một bước: claim đúng được chọn rồi bị trộn mất | 165/375 câu (4 trong 379 câu đủ không có từ nội dung để định vị) có claim đáp án trong top-10 nhưng không làm gốc vì là láng giềng của gốc khác. Tầng 1 có > 20 claim: P(còn đủ) 0,56 (80 câu); ≤ 20: 0,77 (123) | Khám phá | như trên |
| L8 | Lỗi là thiếu, không phải bịa | Test: 118/129 thiếu, 8 rời rạc, 3 sai lệch | Khám phá | `analyze_sufficiency_confirm_2112` |
| L9 | Bản tóm tắt thiếu không kéo xuống dưới mức không ngữ cảnh | 0,233 → 0,318; p Holm 0,071: **giả thuyết H2 bị bác** | Đặt trước | như trên |
| L10 | Lấy thêm bằng chứng thì giúp, và không hại câu một bước | Multi-hop eval 0,242 → 0,467; Δ +0,225 [+0,117, +0,325]; p Holm 0,0001. Test 0,818 → 0,818 (23/23) | Đặt trước | `analyze_test_1812` |
| L11 | Bước nhảy đó không cần đồ thị | Bài ẩn trong 10 ứng viên (eval 120): quét claim 112, quét đoạn thô 114, khớp tên nút 46 | Khám phá, chỉ mức truy xuất | `analyze_hop_eval_gd4_1812` |
| L12 | (Thay bằng L18) Không phải chỉ do ngắn | Val: cắt B2 còn 512 token vẫn phủ 0,88 đáp án; tóm tắt không cắt phủ 0,76 | Khám phá, độ đo từ vựng; chỉ để ở Appendix | `analyze_loss_budget_1812` |
| L13 | Một đoạn thô cạnh tóm tắt lấy lại gần hết, nhưng chỉ ngang đoạn thô cắt ngắn | Test: Full 0,620 → H 0,798, Δ +0,178 [+0,130, +0,220], p < 0,0001; H so với B2 −0,018 [−0,060, +0,025], p 0,48. H so với B2cut: 0,798 và 0,803 (29/31, p 0,90), dù H dài hơn (trung vị 3.116 so với 1.980 ký tự) | Khám phá | `outputs/judge/` |
| L14 | Biết trước câu nào thiếu cũng không cứu được tóm tắt | Cổng lý tưởng (đủ thì dùng tóm tắt, không thì đoạn thô): test 0,758 so với B2 0,815, Δ −0,058 [−0,095, −0,020], p 0,006; multi-hop 0,675 so với 0,708 | Khám phá | `analyze_depth_2112` |
| L15 | CLAIMS đắt hơn nhiều | Test 400: 26.286 (tách claim, triple) + 4.000 (xếp hạng claim gốc) + 5.243 (tóm tắt) + 400 (trả lời) = 35.929 lời gọi, khoảng 90 mỗi câu; B2 gọi 1. Tách claim có thể làm sẵn một lần cho cả kho, khi đó còn khoảng 24 mỗi câu | Mô tả | `outputs/claims_test/report_test_k5.json` |
| L16 | (Chi tiết hơn ở L19, L20) Bằng chứng rơi ở tách claim và ở chặng A1 → A2 | Test, P(đủ): B2 → A1 −0,100 (43/3), p Holm < 0,0001; A1 → A2 −0,140 (67/11), p Holm < 0,0001; A2 → Full −0,030 (43/31), p Holm 0,20. Tập sạch cùng chiều: −0,082 / −0,152 / −0,022. Tỉ lệ ĐÚNG đi cùng: −0,092 / −0,073 / −0,030 | Khám phá, cách đọc chốt trước (mục 10) | `analyze_depth_2112` |
| L17 | Chọn claim gốc theo độ liên quan với câu hỏi giúp một phần, chưa chắc chắn | Test: Full 0,620 → Full-q 0,675, Δ +0,055 [+0,013, +0,098], 30/52, p 0,020, **p Holm 0,060: không có ý nghĩa**; vẫn thấp hơn B2 (84/28). Multi-hop eval: 0,183 → 0,183 (9/9) | Đặt trước (so với B2: khám phá) | `analyze_test_1812` |
| L18 | **Câu kết chính.** Đoạn thô cắt ngắn, không dài hơn bản tóm tắt, hơn cả pipeline | 600 câu: Full 0,615 → B2cut 0,822, **+20,7** [+16,3; +24,7], 36/160, p Holm < 0,0001; test +18,2, câu mới +25,5. B2 → B2cut −1,3 (p 0,44, mô tả), dù P(đủ) giảm 0,952 → 0,887 (45/6) | Đặt trước (K4) | `analyze_gd6_2612` |
| L19 | Rút ngắn danh sách claim làm mất bằng chứng | 600 câu, P(đủ) 0,858 → 0,805, −5,3 [−8,0; −2,7], p Holm 0,0005; **ĐÚNG không đổi** 0,742 → 0,742 (mô tả) | Đặt trước (K1) | như trên |
| L20 | Đồ thị chọn claim, và LLM viết lại: không phát hiện được khác biệt | K2 −1,5 [−3,2; +0,5], p Holm 0,19. K3 −3,3 [−7,2; +0,2], p Holm 0,16. Mô tả: gộp ba bước xếp, viết lại, chia tầng (TreeCut → Full) mất 11,5 điểm ở cả P(đủ) lẫn ĐÚNG | Đặt trước (K2, K3) | như trên |
| L21 | Kết quả chính lặp lại | Câu mới: ĐÚNG 0,885 → 0,605, P(đủ) 0,960 → 0,670. Llama: 0,865 → 0,580, 0,960 → 0,670. ViHERMES: 0,700 → 0,406 (P(đủ) 0,900 → 0,569 chỉ là mô tả, L26). Năm phép so còn lại p Holm < 0,0001. B2cut hơn Full 25,5–29,5 điểm ĐÚNG ở cả ba (mô tả) | Đặt trước (F, M, V) | như trên |
| L22 | Multi-hop, đủ đoạn hai bài: mất nhiều nhất khi rút ngắn claim | P(đủ) 0,967 → A1 0,892 → A1cut **0,492** → TreeCut 0,392 → LayerCut 0,317 → A2 0,283 → Full 0,342; B2cut 0,800. ĐÚNG ở bước rút ngắn 0,608 → 0,358 | Mô tả (khối G) | như trên |
| L23 | Máy không phóng đại phần mất ở multi-hop | Người xác nhận 40/40 câu máy nói mất [0,912; 1,000]; 8/12 câu máy nói đủ | Người chấm (H2) | `check_sufficiency_h2` |
| L24 | Multi-hop thua ở cả ba loại chỉ dẫn, không chỉ câu hỏi theo vị trí | ĐÚNG B2g → Fullg: vị trí 0,647 → 0,265 (34 câu), mục khác 0,714 → 0,310 (42), nội dung 0,750 → 0,477 (44) | Mô tả, loại do người gán (H1) | `analyze_robustness_2512` |
| L25 | Bộ chấm phóng đại phần mất ở bước tách claim | Người xác nhận 14/30 [0,302; 0,639], **dưới ngưỡng**; máy nói đủ thì người đồng ý 10/10. Hiệu chỉnh: 62 → khoảng 29 câu [19; 40] trong 600 | Người chấm (H3) | `check_sufficiency_h3` |
| L26 | Hai bộ chấm yếu hơn trên ViHERMES | Đủ / không đủ: kappa 0,533 [0,20; 0,80], **dưới ngưỡng 0,6**. Judge ĐÚNG hay không: đồng ý 24/30, kappa 0,600 [0,30; 0,87] | Người chấm (H4, 30 mục). Chấm lại H3, H4 sau khi biết kết quả: 15/30 và kappa 0,467, vẫn dưới ngưỡng; nêu ở Appendix F | `check_sufficiency_h4`, `check_sufficiency_h3_h4_v2` |
| L27 | **Điều kiện của L18.** Cắt ngắn chỉ an toàn khi đoạn đúng đứng hạng 1 | 600 câu, ĐÚNG B2 / B2cut / Full. Hạng 1 (472 câu): 0,869 / 0,886 / 0,629. Hạng 2–5 (100): 0,790 / 0,650 / 0,580; B2 → B2cut −14,0 (18/4, p 0,004), Full → B2cut +7,0 (14/21, p 0,31). Không có (28): 0,429 / 0,357 / 0,500. ViHERMES, 75 câu có đoạn nhiễu xen trước bằng chứng: Full 0,373 → B2cut 0,587 (9/25, p 0,009) | Khám phá | `analyze_gd6_2612b`, khối X |
| L28 | **Đủ bằng chứng chưa đủ.** Cả hai ngữ cảnh đều đủ, cùng giới hạn độ dài, tóm tắt vẫn thua | 375 câu B2cut và Full cùng đủ: 0,915 → 0,784, Δ −13,1 [−18,1; −8,5], 67/18, p < 0,0001. Riêng test 250 câu 0,904 → 0,784 (42/12), tập sạch 213 câu 0,934 → 0,826 (31/8), 200 câu mới 125 câu 0,936 → 0,784 (25/6), ViHERMES 82 câu 0,720 → 0,537 (21/6). Hai bài: 37 câu 0,703 → 0,676 (5/4), không thấy. 398 câu B2 và Full cùng đủ: 0,867 → 0,771, 69/31, p 0,0002 **Hiệu chỉnh theo người (GĐ6(2) khối P): còn 5,0 điểm, KTC 95% [0,0; 10,2].** Nguyên nhân chính: model lấy nhầm ý gần giống (12/21) | Khám phá. **Không báo 13,1 một mình**, luôn kèm số hiệu chỉnh; không viết "significant" cho số hiệu chỉnh | như trên; `python -m scripts.check_suff_wrong score p2` |
| L29 | Khoảng cách nhỏ hơn ở câu model tự biết | Test, Full → B2cut: B0 đúng (125 câu) 0,784 → 0,912; B0 không đúng (275) 0,545 → 0,753 | Khám phá; chọn nhóm theo B0 nên chỉ mô tả. Không đưa vào thân bài | như trên |
| L30 | Mention-Hop so thẳng với CLAIMS | Test 0,620 → 0,818 (24/103); hai bài, truy xuất thật, eval 120: 0,183 → 0,467 (4/38); cả hai p < 0,0001 | Khám phá, p chưa hiệu chỉnh | `outputs/judge/` |
| L31 | **Model viết lớn hơn thu hẹp nhưng không xóa khoảng cách** | 200 câu mới, 7B trả lời. C1: CLAIMS 7B viết 0,605 → 14B viết 0,725, +12,0 [+4,5; +19,5], 22/46, p Holm 0,0049. C2: CLAIMS 14B 0,725 → PassagesCut cùng L 0,875, +15,0 [+9,0; +21,0], 7/37, p Holm < 0,0001. Khoảng cách với Passages: 28,0 → 16,5 | Đặt trước (C1, C2). Lần thứ ba dùng 200 câu này | `analyze_gd6_2712` |
| L32 | 14B giúp vì giữ được bằng chứng, chủ yếu ở bước tóm tắt | P(đủ) CLAIMS 0,670 → 0,830 (19/51, p 0,0002). Claims → CLAIMS mất 21,0 điểm P(đủ) ở 7B, 8,5 ở 14B. Khoảng cách Passages → CLAIMS chia theo sufficiency: câu mất bằng chứng 20,0/28,0 (60 câu) → 9,0/16,5 (29 câu); câu cả hai đều đủ 7,5 (132 câu) → 7,0 (163 câu). 14B cũng trả lời: Passages 0,905, PassagesCut 0,885, CLAIMS 0,715 | Mô tả, theo bộ chấm tự động. Phần "đều đủ" có thể bị phóng đại như L28: không nêu số 7,0 trong thân bài | như trên; tính lại từ `outputs/judge/`, `outputs/sufficiency/` |
| L33 | Người viết tóm tắt không thấy câu hỏi | Prompt 5 của bài gốc và prompt tóm tắt của nhóm (theo tầng và phẳng) không có câu hỏi | Đặc điểm thiết kế; đã thử đổi ở L36 | Bài gốc, phụ lục A.2; `src/prompts.py`, `layer_prompt`, `flat_prompt` |
| L34 | Mention-Hop không chỉ là "thêm đoạn" | Hai bài, eval 120: Passages 0,242; Passages-10 0,308 (9/17, p 0,17); Mention-Hop (8 đoạn) 0,467. Passages-10 → Mention-Hop +15,8 [+6,7; +25,8], 9/28, p 0,003, dù Passages-10 dài hơn (trung vị 8.968 so với 7.522 ký tự). Test: 0,793 → 0,818 (22/32, p 0,22). Trên test, bước này thêm đoạn ở 374/400 câu mà không làm giảm độ đúng | Khám phá | `outputs/judge/B2-10_*`, `B2+hop-m10n3_*` |
| L35 | Lỗi judge không xóa được câu kết chính | Ở P2, người cho là đúng 11/32 câu trả lời CLAIMS mà máy chấm không đúng. Trả lại tỉ lệ này cho nhóm A: +20,7 còn 16,8 điểm (36/137). Trả lại cho cả 160 câu, không sửa chiều ngược lại: còn **11,5 điểm** (36/105, p < 0,0001) | Kiểm độ nhạy, sau khi thấy kết quả | tính lại từ `outputs/judge/`, phiếu P2 |
| L36 | **Thêm câu hỏi vào prompt tóm tắt không cứu được pipeline** | 600 câu, cùng claim, đồ thị, cây. Q1: CLAIMS 0,615 → CLAIMS+Q 0,620, +0,5 [−4,0; +5,0], 98/101, p Holm 0,89. Q2: CLAIMS+Q 0,620 → PassagesCut-Q 0,787, **+16,7** [+12,3; +20,8], 50/150, p Holm < 0,0001. Q1 lệch chiều giữa test (−4,3) và 200 câu mới (+10,0); Q2 cùng chiều (+18,8; +12,5). Chấm lại câu trả lời CLAIMS cũ thì Q1 là −1,0 (p 0,72), kết luận không đổi. Mô tả: FlatSum+Q 0,693, hơn CLAIMS+Q 7,3 điểm (57/101, p 0,0006) | Đặt trước (Q1, Q2) | `analyze_gd6_2812`, khối Q |
| L37 | Có câu hỏi thì giữ thêm bằng chứng, nhưng model viết hay tự trả lời sai | P(đủ) 0,675 → 0,722 (74/102, p 0,04). Ngữ cảnh thiếu 178 → 105, ngữ cảnh **nói ngược** đáp án 4 → 60 trong 600 câu (tóm tắt phẳng 5 → 37) | Mô tả, theo bộ chấm tự động, chưa có người kiểm | như trên; đếm `loai` ở `outputs/sufficiency/` |
| L39 | Có câu tóm tắt cứu được | CLAIMS đúng mà Passages không đúng: 38/600 câu; ở 31 câu trong đó cả hai ngữ cảnh đều đủ. `medicine_5992`: đoạn thô có câu "nguy cơ gây độc, phát triển khối u gan ở chuột" mà model trả lời triệu chứng quá liều; CLAIMS và PassagesCut đúng, FlatSum sai | Mô tả | `outputs/judge/`, `outputs/sufficiency/` |
| L40 | Phân rã trên test, cùng một bản Passages với Bảng 1 | Khoảng cách 19,0 điểm (0,810 → 0,620): câu máy nói mất 11,75; câu người xác nhận (85) **11,0** (58%). Với bản Passages chính thức là 12,5 và 11,25 trong 19,5 (L4) | Khám phá | tính lại từ `outputs/judge/B2-gd6_test`, `Full-gd6_test`, phiếu người chấm |
| L41 | Kết quả chính lặp lại khi chạy lại trọn pipeline | Test 400, thứ tự câu đảo ngược, cache trống: CLAIMS 0,620 → 0,625 (47/49, p 0,92); P(đủ) 0,678 → 0,660 (41/34, p 0,49). Vẫn kém Passages 18,5 điểm [13,5; 23,5] (25/99) và PassagesCut 17,75 điểm (27/98), cả hai p < 0,0001. Từng câu thì dao động: chỉ 10/400 bản tóm tắt trùng từng chữ, 96 câu đổi nhãn đúng | Mô tả, quy tắc đọc viết trước | `analyze_rerun_2912`, `docs/giai_doan_6(3)/README.md` mục 12 |
| L38 | **Khi đoạn đúng ở hạng 2–5: đoạn đủ vẫn hơn CLAIMS, đoạn cắt thì không** | 464 câu mới, 464 bài. R1: CLAIMS 0,629 → Passages 0,703, **+7,3** [+2,4; +12,7], 59/93, p Holm 0,014. R2: CLAIMS → PassagesCut 0,610, −1,9 [−6,9; +3,0], 77/68, p Holm 0,51. R3: Passages → PassagesCut −9,3 [−13,1; −5,4], 69/26, p Holm < 0,0001. Mô tả: hạng 2 (299 câu) R1 +11,4; hạng 3–5 (165 câu) R1 0,0 (29/29), R2 −9,1 (34/19) | Đặt trước (R1–R3) | như trên, khối R |

**Bản B2 nào:** trên test, B2 chính thức là 0,815, bản sinh lại cùng lượt với cấu hình GĐ6 là 0,810. Mọi số "600 câu" và mọi phép so với B2cut dùng bản sinh lại; L1 dùng bản chính thức; **Bảng 1 dùng bản sinh lại (từ bản 9)**. A1, A2 trên test là bản cũ. Phép so với Mention-Hop dùng bản sinh cùng lượt với nó: 0,818 trên test, 0,242 trên câu hai bài.

**Đã thử và không dùng:** điểm reranker (hạng 1, hoặc khoảng cách hạng 1 và 2) không báo được lúc nào cắt ngắn an toàn. Hai tín hiệu cho hướng trái nhau, và chênh B2 → B2cut ở nhóm khoảng cách thấp không có ý nghĩa (28/19, p 0,24). Vì vậy quy tắc ở 1.5 nói theo điều kiện, không đưa ngưỡng.

**Không phải do model thứ hai bị cắt khi tách claim:** Llama có 145/986 lượt tách claim chạm giới hạn, nhưng claim của nó phủ từ của đoạn tốt hơn Qwen (0,851 so với 0,746; GĐ6, 4.4).

**Không phải do cài đặt cắt cụt.** Câu có ít nhất một bản tóm tắt không kết thúc bằng dấu câu (63 câu): còn đủ 0,698; câu không có (316): 0,703. Bước nén KMeans chỉ chạm 6 câu đủ trên test.

**Không chỉ do câu xa gốc vốn khó hơn (multi-hop).** Với đoạn thô, câu có claim ngoài cây đúng 0,778, câu có claim ở gốc đúng 0,750; sau tóm tắt là 0,278 và 0,562. Riêng tầng 2+ khó hơn sẵn (0,538). Trên test thì độ khó có lệch (0,875 / 0,833 / 0,667), nên không dùng test để nói về độ sâu.

**L6 bền với cách định nghĩa:** đổi cách phá hòa, hoặc chỉ giữ claim phủ ≥ 0,5 đáp án, thì tầng 2+ và ngoài cây trên multi-hop vẫn ở 0,10–0,22, gốc vẫn 0,85–0,91. Trên test, tầng 2+ chỉ có 12 câu nên không nói gì về nó. Mốc 20 claim ở L7 chọn sau khi xem số liệu, phải ghi rõ.

---

## 4. Dàn ý từng phần

**Cách viết về chấm tay (Tuấn chốt 26/12):** chỉ viết là *có người chấm đối chiếu*, và chỉ ở chỗ cần. Không nêu số người, số mục, kappa hay mức đồng ý, ở cả thân bài và Appendix. Vẫn phải có tiêu chí chấm (giảng viên yêu cầu). Số chi tiết nằm ở `docs/giai_doan_6/` và mục 3, 10–12 của file này.

**Cách viết về hạn chế (Tuấn chốt 26/12): không phơi điểm yếu quá mức.** Mỗi hạn chế nói một lần, một câu, ở đúng một chỗ; chi tiết phụ xuống Appendix; không tự hạ mình ở Abstract, Introduction và Conclusion. Ranh giới: vẫn ghi điều gì mà thiếu nó người đọc sẽ hiểu sai một con số trong bài. Vì vậy số nào người chấm đã hiệu chỉnh thì báo số hiệu chỉnh, không báo số máy cao hơn.

Giới hạn 4 trang, chỉ trừ References. **Ngân sách 2.050 từ, tính cả trích dẫn trong dòng**, cộng Hình 1 (hai cột, cao tối đa 5,4 cm), Hình 2 (một cột, cao tối đa 4,5 cm) và Bảng 1 (14 hàng, cỡ chữ mặc định). Đo bằng một bản nháp thử viết đủ mọi ý dưới đây, không phải chữ độn: xem cuối mục này. Thứ tự và tên mục theo yêu cầu giảng viên.

**Quy tắc để không mập mờ (bản 9):**
- **Một bản Passages cho mọi phép so một bước:** bản sinh lại cùng lượt (test 0,810; 600 câu 0,835). Không dùng 0,815 và khoảng cách 19,5 điểm trong báo cáo. Riêng Mention-Hop so với bản Passages chạy cùng lượt với nó: chỉ ghi "23 mất, 23 được", không ghi thêm một mức Passages thứ ba. Chú thích Bảng 1 có một câu: các lượt chạy lại dao động 0,810–0,818.
- **Hai thiết lập của tập hai bài phải gọi tên khác nhau:** *real retrieval* (Passages 0,242; chỉ ở 6.4) và *gold-pair* (cho sẵn hai đoạn vàng, Passages 0,708; chỉ ở Hình 2b và 6.3).
- **Hai loại "điểm" phải phân biệt:** *đóng góp* vào khoảng cách chung (14,5; 6,3; 1,2) và *chênh trong nhóm* (khoảng 5 điểm). Câu nào cũng ghi rõ loại nào.
- **Số nào nêu trong Abstract phải tìm thấy ở Bảng 1 hoặc trong mục 6.**
- Kí hiệu † cho mọi phép so khám phá, giải thích một lần ở mục 5.

### Abstract (155 từ)

> CLAIMS answers biomedical questions from multi-level summaries of a local knowledge graph instead of retrieved passages, but its evaluation does not ask whether the summaries still contain the evidence. We re-implement it for open-ended Vietnamese medical QA and keep an evidence ledger: after every operation we label whether the context is still sufficient and whether the answer is correct. On 600 ViMedAQA questions with fixed retrieval, summaries lower accuracy from 83.5% to 61.5%, while passages truncated to at most the summary length keep 82.2%. Questions whose evidence is lost account for most of this gap. The gap recurs with a second LLM and on Vietnamese healthcare regulations; neither a 14B writer nor showing the writer the question closes it. When the gold passage is retrieved but not ranked first, full passages still win but truncated ones do not. On 120 two-article questions we built, adding passages of mentioned entities raises accuracy from 24.2% to 46.7% without a graph.

Có đủ năm ý giảng viên đòi: bài toán, phương pháp, dữ liệu, thực nghiệm, kết quả.

### 1. Introduction (250 từ)

1. **Mở bằng một câu hỏi thật:** "thuốc Betmiga 50 mg có vào sữa mẹ không". Cùng 5 đoạn nguồn, đoạn thô cho câu trả lời đúng (được dự đoán là có), tóm tắt nhiều tầng dẫn tới "tài liệu không đề cập". Trỏ Hình 1. Người mẹ đang cho con bú mất đúng lời cảnh báo cần biết, và không có gì trong bản tóm tắt báo cho người đọc là nó đã mất.
2. **Khoảng trống:** một câu nói CLAIMS làm gì (tách claim, nối thành đồ thị cục bộ, tóm tắt theo tầng). Bài gốc đo faithfulness (không bịa), relevancy, source diversity; đạt cả ba vẫn có thể thiếu đúng câu mà câu hỏi cần. Mới thử trên trắc nghiệm tiếng Anh, tác giả để ngỏ câu hỏi mở.
3. **Câu hỏi nghiên cứu:**
   - **RQ1.** Tóm tắt nhiều tầng có hơn đoạn thô, và hơn đoạn thô cắt không dài hơn nó, trên QA y khoa tiếng Việt câu hỏi mở không?
   - **RQ2.** Mỗi thao tác làm mất bao nhiêu bằng chứng, và bao nhiêu phần khoảng cách **rơi vào** câu bị mất bằng chứng? (không viết "giải thích được" hay "gây ra")
   - **RQ3.** Khi truy xuất thiếu bằng chứng, cái gì giúp, và có cần đồ thị không?
4. **Đóng góp (3 gạch, mỗi gạch tối đa 3 dòng):**
   - **Sổ cái bằng chứng** (*evidence ledger*) cho một pipeline tóm tắt đồ thị đã công bố: độ đủ và độ đúng sau từng thao tác trong sáu thao tác, có đối chứng cắt ngắn, phép so chính đặt trước.
   - Phân rã khoảng cách: phần lớn rơi vào câu mất bằng chứng; hai cách sửa hiển nhiên (model viết lớn hơn, prompt có câu hỏi) không xóa được.
   - Dữ liệu tiếng Việt: 180 câu hỏi hai bài, 664 câu ViMedAQA mới dùng để đánh giá (200 + 464), nhãn lỗi của 500 câu khác; và Mention-Hop, bước lấy thêm không cần đồ thị.

### 2. Problem Description (140 từ + Hình 1)

Phải đọc được mà chưa cần phần Method.

- **Phát biểu và ý nghĩa:** trả lời câu hỏi y khoa tiếng Việt từ một kho bài đóng; câu trả lời phải dựa trên kho.
- **Đầu vào:** câu hỏi *q*, kho *D* gồm 2.665 bài youmed.vn. **Đầu ra:** 1–3 câu tiếng Việt. **Ràng buộc:** chỉ dùng ngữ cảnh được cấp, LLM 7–14B chạy trên GPU miễn phí.
- **Hình thức:** *P(q)* là 5 đoạn truy xuất; *T* là phép biến đổi ngữ cảnh; *a = LLM(q, T(P))*. Giữ nguyên *P*, chỉ thay *T*; **riêng 6.4 thay *P***.
- **Định nghĩa đủ:** *T(P)* đủ nếu chứa ý chính của đáp án mẫu (danh sách: ít nhất nửa số mục), gắn đúng đối tượng được hỏi, và không có câu nói ngược lại về chính đối tượng đó. Câu hai bài cần thêm câu nối tới thực thể ẩn: ghi ở Appendix E.
- **Ngoài phạm vi:** tư vấn lâm sàng, cập nhật kiến thức y khoa, huấn luyện model.
- **Ví dụ vào / ra và hình:** Hình 1.

### 3. Related Work (155 từ, 3 đoạn, viết theo ý)

1. **Tóm tắt và đồ thị trong RAG:** RAPTOR, GraphRAG, SiReRAG, CLAIMS cho model đọc bản tóm tắt; NavTree và Gong dùng cấu trúc để tìm rồi trả nguyên văn; Laitenberger: đoạn gốc hơn RAPTOR ở cùng ngân sách.
2. **Biến đổi ngữ cảnh làm mất gì:** Łajewska, KEEP-Bench (mất bằng chứng khi nén), Ross (giữ được đáp án quyết định phần lớn độ đúng). **Hai kết quả ngược chiều phải nêu:** Panthi (nén cứu được một số câu) và Wang, TREC 2026 (claim được chấm hơn tài liệu thô ở câu trả lời dài, model lớn).
3. **Lỗi do ngữ cảnh hay do model:** Joren; Jonah (đồ thị giúp khi lấy thêm bằng chứng còn thiếu, không giúp khi chỉ viết lại điều đã có). Kết bằng câu định vị ở mục 2.

RAG vs. GraphRAG, Nishida, An, RECOMP, Zarrinkia: trích gộp trong ngoặc nếu còn chỗ, không thì ở Appendix.

### 4. Method (200 từ)

- **CLAIMS cài lại:** tách claim (hai lượt, như bài gốc) → mỗi claim một triple → gộp thực thể (UPGMA 0,8) → rerank, lấy 10 claim → **xếp lại 10 claim theo điểm bản tóm tắt thử của láng giềng 1 bước** → bỏ claim là láng giềng của claim đã giữ, còn lại là *gốc* → tóm tắt từ tầng ngoài vào gốc; **prompt tóm tắt không có câu hỏi, như bài gốc**; CLAIMS+Q là bản có câu hỏi (một vế). Hình 1 là sơ đồ kiến trúc.
- **Khác bài gốc** (một vế cho mỗi ý): prompt tiếng Việt; Qwen2.5-7B thay Mistral-7B; câu hỏi mở thay trắc nghiệm; một kho thay bốn; không viết lại câu hỏi hay HyDE vì Recall@10 mức bài đã 98,2%. Tự cài lại vì link code của bài không truy cập được.
- **Sáu thao tác, viết thành chuỗi có tên thao tác:** Passages → *extract* → Claims → *trim* → ClaimsCut → *select by graph* → GraphCut → *order by layer* → LayerCut → *rewrite* → FlatSum → *summarize by layer* → CLAIMS. Hình 2 dùng đúng sáu tên này. Một câu cho FlatSum: tóm tắt một lượt quanh mỗi gốc.
- **Cấu hình có chữ *Cut*:** chỉ chọn và xếp lại chữ đã có, **không viết lại**. Không viết "không gọi LLM": claim do LLM tách, và GraphCut dùng thứ hạng từ bản tóm tắt thử.
- **Giới hạn độ dài:** không dài hơn **bản tóm tắt ngắn nhất đã sinh cho chính câu đó**. Trên 600 câu là min(FlatSum, CLAIMS); trên 464 câu và ViHERMES chỉ có CLAIMS nên là độ dài CLAIMS.
- **Đối chứng:** PassagesCut giữ đoạn theo hạng tới khi đủ giới hạn đó.
- **Mention-Hop:** tìm tên bài khác được nhắc trong claim của 5 đoạn, thêm 3 đoạn điểm rerank cao nhất vào sau 5 đoạn gốc. **Chạy cho mọi câu, không cần biết trước câu nào thiếu bằng chứng.**

### 5. Experimental Setup (345 từ, gồm khoảng 40 từ trích dẫn công cụ)

- **ViMedAQA** (Tran et al., 2024): 44.313 câu, câu hỏi do Gemini sinh rồi người kiểm. Không huấn luyện nên không dùng train. Dev: 100 câu val để chỉnh prompt. Đánh giá 600 câu: 400 câu test, chia đều bốn chủ đề (bộ phận cơ thể, bệnh, thuốc, dược liệu), và **200 câu mới**, mỗi cấu hình chạy một lần. **464 câu nữa**, mỗi bài một câu, có đoạn đúng ở hạng 2–5; báo riêng, không gộp vào 600.
- **Tiền xử lý:** chia theo mục, đoạn tối đa 1.200 ký tự (gối 200), ra 29.322 đoạn; chuẩn hóa Unicode.
- **Chất lượng dữ liệu:** nhóm rà tay 500 câu val và test, 106 câu có lỗi. Tập sạch 316 câu test cho cùng kết luận.
- **Hai bài (tự xây):** 180 câu do Claude Opus 5.5 sinh từ cặp bài, lọc để bài thứ hai không lọt top-5; 60 dev / 120 eval, tập eval có người kiểm. **Dùng ở hai thiết lập, nêu tên ngay tại đây:** truy xuất thật (6.4) và *gold-pair* (Hình 2b).
- **ViHERMES** (Nguyen et al., 2026): 160 câu về quy định y tế Việt Nam, ngữ cảnh cho sẵn, chỉ báo tỉ lệ ĐÚNG.
- **Model:** BM25 + bge-m3, RRF, bge-reranker-v2-m3; Qwen2.5-7B-Instruct AWQ, vLLM, greedy, seed 42, 2 × T4. Trên 200 câu mới: Llama 3.1 8B làm lại mọi bước; Qwen2.5-14B thay phần viết.
- **Độ đo:** ROUGE-L (tự động; BLEU-4, BERTScore ở Appendix) và **tỉ lệ ĐÚNG** do Gemini 3.5 Flash-Lite chấm: có ý chính của đáp án mẫu (danh sách: ít nhất nửa số mục) và không mâu thuẫn; đúng một phần tính 0.
- **Bộ chấm sufficiency:** cùng model, thấy câu hỏi, đáp án mẫu, ngữ cảnh; không thấy câu trả lời hay tên cấu hình; chép bằng chứng cho từng ý, luật cố định ra nhãn. Có người chấm đối chiếu cả hai bộ chấm theo cùng tiêu chí, không thấy nhãn máy.
- **Thống kê:** McNemar chính xác, Holm trong từng nhóm phép so đặt trước, CI bootstrap 95%. Nhãn của bốn cấu hình trên 400 câu test đã biết trước khi đặt nhóm phép so từng bước: một câu. † cho phép so khám phá.

### 6. Results and Analysis (610 từ, phần quan trọng nhất)

Chia khoảng 205 / 125 / 90 / 75 / 115 từ cho năm mục con. Mỗi đoạn mở bằng một câu kết luận in đậm, tiếp theo là số, rồi **nguyên nhân**. Tiêu đề mục con trỏ tới RQ.

**6.1 Raw passages beat summaries (RQ1).** Bảng 1. Không dùng tiêu đề cũ "Cutting beats summarizing", vì trái với kết quả ở hạng 2–5.
- **Cắt giữ được thứ mà tóm tắt làm mất:** 600 câu: CLAIMS 0,615, PassagesCut 0,822, Passages 0,835 (L18); **ROUGE-L cùng chiều** (0,390; 0,511; 0,496 trên test). Lặp lại với Llama (0,580 so với 0,875) và ViHERMES (0,406 so với 0,663) (L21). **Chi phí, một câu:** CLAIMS khoảng 90 lời gọi LLM mỗi câu, PassagesCut một (L15). **Kèm đoạn hạng 1 vào tóm tắt †, một câu:** lấy lại gần hết trên test (0,798) nhưng chỉ ngang PassagesCut (0,803) (L13).
- **Hai cách sửa không đủ (đặt trước):** 14B viết đưa CLAIMS từ 0,605 lên 0,725, vẫn kém PassagesCut 15,0 điểm (L31). Có câu hỏi trong prompt: +0,5 điểm, kém PassagesCut-Q 16,7 (L36). Nguyên nhân (L37): ngữ cảnh nói ngược đáp án tăng từ 4 lên 60 câu, vì model viết trả lời luôn.
- **Cắt cần xếp hạng tốt (đặt trước, L38):** đoạn đúng ở hạng 2–5 thì Passages vẫn hơn CLAIMS (0,703 so với 0,629), PassagesCut thì không (0,610). **Nói luôn trong thân bài:** phần hơn đến từ hạng 2 (+11,4), ở hạng 3–5 không thấy khác biệt †. Không đẩy xuống Appendix, vì thiếu câu này thì hiểu sai con số +7,3.
- **Ngược với bài gốc:** ở Bảng 13 của họ, CLAIMS hơn đoạn thô, và đoạn thô gần như không hơn không ngữ cảnh. Ở nhóm, đoạn thô đưa 0,313 lên 0,810. Nêu cách giải thích ở 1.3 ý 5 như một khả năng, kèm các khác biệt về bài toán, kho, model.

**6.2 Most of the gap falls on questions that lost evidence (RQ2).** Giữ chữ *falls on*: đây là phép cộng, không phải nhân quả.
- **Đóng góp vào khoảng cách 22,0 điểm †:** 173 câu mất bằng chứng 14,5; 398 câu cả hai đều đủ 6,3; phần còn lại 1,2. Trên test, câu được người xác nhận chiếm **11,0 trong 19,0 điểm** (L40). Lỗi chủ yếu là **thiếu** (118/129 trên test). 14B viết: P(đủ) 0,670 → 0,830, nên model lớn giúp nhờ giữ bằng chứng (L32, mô tả).
- **Đủ vẫn chưa đủ †:** *trong nhóm câu* mà PassagesCut và CLAIMS đều đủ, CLAIMS vẫn kém khoảng 5 điểm sau khi người chấm đối chiếu (L28). Nguyên nhân hay gặp nhất: model lấy nhầm một ý gần giống nằm cạnh. Appendix B: số máy 13,1, cách hiệu chỉnh, KTC 95% [0,0; 10,2].

**6.3 No single step is to blame (RQ2).** Hình 2.
- Đặt trước: chỉ rút ngắn claim có ý nghĩa ở P(đủ) (−5,3), mà độ đúng không đổi: **bằng chứng và độ đúng không luôn đi cùng nhau**. Chọn bằng đồ thị −1,5 và viết lại −3,3: không phát hiện được.
- Mô tả †: độ đúng giảm ở tách claim (−9,3), viết lại (−6,3), chia tầng (−4,2).
- Gold-pair: rút ngắn là lần rút lớn nhất, −40,0 điểm P(đủ) và −25,0 điểm ĐÚNG. Một danh sách xếp hạng chung dễ bỏ hẳn claim của một bài; đây là cách giải thích.

**6.4 Missing evidence must be fetched (RQ3).** Truy xuất thật. Mention-Hop 0,242 → 0,467 (120 câu hai bài, p Holm 0,0001), không đổi trên test (23 mất, 23 được). Không chỉ nhờ thêm chữ: mười đoạn xếp hạng thường, dài hơn, chỉ đạt 0,308 (L34 †). Không cần đồ thị: quét tên trong đoạn thô tìm ra bài ẩn ngang quét claim (114 so với 112 trên 120), khớp tên nút đồ thị chỉ 46. Cùng chiều với Jonah et al.: trích, không nhận là phát hiện mới.

**6.5 Error analysis.** 152 câu CLAIMS không đúng trên test: lỗi dữ liệu 53, truy xuất 5, tóm tắt làm mất 53, sinh câu trả lời 41. Ba ca, mỗi ca một, hai câu (ca mất bằng chứng đã có ở Hình 1):
- **CLAIMS làm tốt (ca mới ở bản 9):** `medicine_5992`, khoản đông hoa dùng lâu, nồng độ cao. Passages trả lời triệu chứng quá liều; CLAIMS trả lời đúng nguy cơ u gan ở chuột. PassagesCut cũng đúng, nên không cần viết lại. Nền: CLAIMS đúng mà Passages sai ở 38/600 câu (L39).
- **Gán nhầm thực thể, tự mâu thuẫn:** `drug_2648`. Nguồn ghi "chưa ghi nhận triệu chứng quá liều Ampelop"; đoạn kế bên liệt kê triệu chứng quá liều của Ameflu. Tóm tắt giữ câu đúng, rồi viết ngay sau đó các triệu chứng của Ameflu như của Ampelop, và câu trả lời lặp lại. (Thay `drug_9595` và `medicine_3101` ngày 29/12: hai ca cũ không lặp lại đúng kiểu lỗi khi chạy lại; ca này sai cùng kiểu ở cả hai lượt, L41.)
- **Ca khó, mất câu nối:** `mhf_127`. Quá liều Natrilix SR → suy hô hấp. Tóm tắt giữ "buồn ngủ là triệu chứng của suy hô hấp mạn tính" nhưng mất câu nối với quá liều.
- **Mention-Hop thất bại** (`disease_15617`, đoạn thêm làm lệch trọng tâm): Appendix.

### 7. Conclusion and Future Work (110 từ)

- Trả lời RQ1–RQ3, mỗi câu một câu: tóm tắt thua đoạn thô mà nó thay, chủ yếu ở câu mất bằng chứng; 14B thu hẹp, thêm câu hỏi thì không; thiếu bằng chứng thì lấy thêm tốt hơn tóm tắt.
- **Limitations, bốn ý, mỗi ý một câu:** (1) bản cài lại chưa đối chiếu được với code gốc; (2) model viết và model trả lời không quá 14B, prompt có câu hỏi chỉ thử một bản; (3) nhãn ĐÚNG và nhãn đủ là nhãn tự động, có người chấm đối chiếu trên mẫu; (4) câu hai bài do LLM sinh và thuận lợi cho khớp tên. Gemini cùng họ với model sinh câu hỏi ViMedAQA, công suất phép so và độ khắt khe của bộ chấm sufficiency: Appendix.
- **Hướng phát triển, mỗi ý bám một kết quả:** báo sufficiency và baseline cắt ngắn cạnh faithfulness (L18, L28); chia ngân sách claim theo bài (L22); trích nguyên văn thay vì viết lại khi đã biết câu hỏi (L37); thử tài liệu dài vượt cửa sổ và model viết lớn hơn 14B (L31; kết quả ngược chiều của Wang ở model lớn).

### 8. Summarization of the Proposed Method (55 từ)

**Keep, cut, fetch:** giữ đoạn thô; ngữ cảnh buộc phải ngắn thì cắt theo hạng, khi reranker đáng tin; thêm đoạn của bài được nhắc tên. Không viết "khi thiếu bằng chứng thì lấy thêm": nhóm không có bộ phát hiện thiếu, Mention-Hop chạy cho mọi câu và không làm giảm độ đúng trên test. So thẳng với CLAIMS †: 0,620 → 0,818 trên test, 0,183 → 0,467 trên câu hai bài (L30). Không gọi là "cải tiến CLAIMS nhờ đồ thị". Ghi rõ cắt và lấy thêm được thử riêng, chưa gộp.

### 9. Data, Source Code and Notebook (20 từ)

Link Google Drive: thư mục `nop_bai` (ID `116gywdXnOfPYkm76nzFL4tSX22LvVcZ9`), không phải thư mục cha `NLP-final`; license CC BY-NC 4.0 của ViMedAQA.

### Appendix (không chứa nội dung bắt buộc)

A. Prompt. B. Bảng khoảng cách chia theo sufficiency, hiệu chỉnh theo người chấm, công suất phép so (thấy được hiệu ứng khoảng 5 điểm), độ tin cậy của bộ chấm sufficiency (gồm: bước rút ngắn claim chưa được người chấm riêng), độ nhạy của câu kết chính với lỗi judge (L35), giả thuyết đặt trước bị bác: tóm tắt thiếu bằng chứng không kém hơn không có ngữ cảnh (L9). Kết quả L36 tách test và 200 câu mới, FlatSum+Q; bảng L38 tách hạng 2 và 3–5. Bảng đủ cấu hình: năm cột ở mục 5, BLEU-4, BERTScore, tập sạch, Full-q, ngữ cảnh vàng, bốn phép so cũ trên test (dùng bản Passages chính thức 0,815, ghi rõ); bản 14B viết chia theo sufficiency và bản 14B trả lời (L32). C. Multi-hop 180 câu, Passages-10. D. Kiểm độ sâu trong cây (L6, L7). E. Tiêu chí chấm của judge, của bộ chấm sufficiency và của người chấm đối chiếu; phân xử nhãn lỗi có LLM hỗ trợ. F. Thêm ví dụ. G. Khai báo dùng AI.

**Phải khai ở Appendix hoặc trong bài:** ViHERMES cũng do LLM sinh; dữ liệu của họ không ghi license riêng (repo `ura-hcmut/ViHERMES`, code MIT) nên nhóm không phát tán lại, chỉ dẫn link; Llama và bản 14B viết đều chạy trên cùng 200 câu mới, CLAIMS+Q chạy trên cùng 600 câu, nên không phải mẫu độc lập thêm.

**Đo độ dài (28/12, bản 9).** Các lần trước dàn bằng chữ độn lấy từ bài gốc, nhiều từ dài hơn văn thật nên ra ngân sách thấp (1.820 từ). Lần này viết hẳn một bản nháp thử tiếng Anh có đủ mọi ý ở trên, trên đúng `acl.sty`, không đổi định dạng, dịch bằng Tectonic. Bản nháp chỉ để đo, chưa phải báo cáo.

| Bản nháp (Bảng 1 đủ 14 hàng) | Số từ | Hình 1 / Hình 2 cao | Kết quả |
|---|---|---|---|
| Chưa có trích dẫn công cụ | 2.035 | 5 / 4,5 cm | vừa 4 trang, dư khoảng 13 dòng |
| Thêm trích dẫn công cụ | 2.096 | 5 / 4,5 và 5,8 / 5 cm | vừa cả hai |
| Đủ mọi ý ở mục này | 2.119 | 5 / 4,5 và 5,4 / 4,5 cm | vừa cả hai |
| Như trên | 2.119 | 5,8 / 5 cm | **tràn sang trang 5** |
| Thêm một câu 25 từ | 2.144 | 5 / 4,5 cm | lúc vừa, lúc tràn, tùy chỗ thêm |

Chọn **2.050 từ** để còn khoảng an toàn. Bản nháp đủ ý dài 2.119 từ, nên khi viết phải gọn hơn khoảng 70 từ.

Hình trong bản nháp là khung trống, nên vẽ xong hai hình phải dàn lại. Nếu tràn: bỏ hàng LayerCut rồi GraphCut ở Bảng 1 trước (Hình 2 đã có hai bước này), sau đó mới bớt chữ ở mục 3, 4. Không đụng tới các ý bắt buộc ở mục 9.

---

## 5. Hình và bảng

**Hình 1 (hai cột): pipeline trên một câu thật, `drug_5630`.** Vừa là sơ đồ kiến trúc, vừa là ví dụ vào / ra. Trên: chuỗi hộp thao tác. Dưới mỗi hộp: câu bằng chứng còn hay mất, và câu trả lời. Có một đồ thị nhỏ `c3` nối `c20` qua nút "thuốc Betmiga 50 mg".

| Bước | Nội dung thật | Đủ? |
|---|---|---|
| Câu hỏi | Thuốc Betmiga 50 mg có xuất hiện trong sữa mẹ không? | |
| Đáp án mẫu | Theo dự đoán là có thể, do mirabegron bài tiết qua sữa của động vật gặm nhấm | |
| Passages | "Thuốc được dự đoán là có trong sữa mẹ do mirabegron được bài tiết qua sữa của động vật gặm nhấm" → **dự đoán là có** | đủ |
| Claims | `c3` "có trong sữa mẹ do mirabegron được bài tiết qua sữa", đứng đầu danh sách (7,09; mọi claim khác trong 10 claim đều dưới 0) → **có** | đủ |
| Chọn gốc | cả 10 claim nối vào một nút, nên chỉ có một gốc: `c20` "không được nghiền nát" (điểm tóm tắt thử 9,18; `c3` là 7,50). `c3` chỉ còn là một trong 32 láng giềng | |
| FlatSum | không còn câu nào về sữa mẹ → **tài liệu không đề cập** | không đủ |
| CLAIMS | cả bản tóm tắt chỉ nói về việc không nghiền, không nhai viên thuốc → **tài liệu không đề cập** | không đủ |

**Vì sao đổi từ `drug_8906` (28/12, sau khi duyệt bản 9):** chạy lại CLAIMS trên Colab, `drug_8906` ra đáp án đúng, nên không dùng làm ví dụ chính được. Cách chọn ca mới: câu test sạch, ba bản cắt ngắn từ claim cùng Passages, PassagesCut, Claims đều đủ và đúng, FlatSum và CLAIMS đều không đủ và sai. Có 4 câu: `body-part_1114`, `drug_5630`, `drug_8906`, `medicine_7754`. **Điều kiện:** chỉ dùng `drug_5630` nếu lượt chạy lại (`docs/giai_doan_6(3)/README.md`, mục 12) cũng sai và không đủ; không thì lấy câu còn lại trong bốn câu lặp lại được. **Đã kiểm trên Colab 28/12 (một T4, chạy từ đầu):** `drug_5630` ra cùng bản tóm tắt và cùng câu trả lời, trùng từng chữ; `body-part_1114` vẫn sai; `medicine_7754` ra đúng. **Lượt Kaggle 29/12:** `drug_5630` lại trùng từng chữ cả bản tóm tắt lẫn câu trả lời, tức điều kiện đã đạt; giữ làm Hình 1.

Chú thích phải ghi: ví dụ được **chọn**, trong 4 câu sạch có cùng kiểu; phần tiếng Việt có bản dịch tiếng Anh.

**Hình 2 (một cột, hai ô): sổ cái bằng chứng.** Mỗi thao tác hai cột cạnh nhau: thay đổi P(đủ) và thay đổi ĐÚNG, tính bằng điểm. Ô (a) 600 câu, ô (b) 120 câu hai bài, thiết lập *gold-pair* (cho sẵn hai đoạn vàng). Tên thao tác trên trục dùng đúng sáu tên ở mục 4: extract, trim, select by graph, order by layer, rewrite, summarize by layer. Dấu sao ở bước đặt trước có ý nghĩa; gạch chéo ở cột P(đủ) của bước tách claim (người chấm chưa xác nhận). Đọc được khi in đen trắng.

| Thao tác | P(đủ), 600 câu | mất/được | ĐÚNG, 600 câu | mất/được | P(đủ), hai bài | ĐÚNG, hai bài |
|---|---|---|---|---|---|---|
| Số dư đầu (Passages) | 0,952 | | 0,835 | | 0,967 | 0,708 |
| Tách claim | −9,3 | 62/6 | −9,3 | 94/38 | −7,5 | −10,0 |
| Rút ngắn (đặt trước) | **−5,3** * | 51/19 | 0,0 | 36/36 | **−40,0** | **−25,0** |
| Chọn bằng đồ thị (đặt trước) | −1,5 | 23/14 | −1,2 | 24/17 | −10,0 | +5,8 |
| Xếp theo tầng | −3,3 | 43/23 | −1,0 | 58/52 | −7,5 | −0,8 |
| LLM viết lại (đặt trước) | −3,3 | 69/49 | −6,3 | 90/52 | −3,3 | −8,3 |
| Chia nhiều tầng | −4,8 | 77/48 | −4,2 | 86/61 | +5,8 | +3,3 |
| Số dư cuối (CLAIMS) | 0,675 | | 0,615 | | 0,342 | 0,358 |

**Bảng 1: kết quả chính** (bản 9: thêm hai cột 600 câu, để số ở Abstract tra được ngay trong bảng, và cột P(đủ), để bảng khớp với tên bài)

| Cấu hình | ROUGE-L, test 400 | ĐÚNG, test 400 | ĐÚNG, 600 câu | P(đủ), 600 câu |
|---|---|---|---|---|
| NoContext | 0,356 | 0,313 | – | – |
| NoRerank | 0,501 | 0,790 | – | – |
| Passages | 0,496 | 0,810 | **0,835** | **0,952** |
| **PassagesCut** | 0,511 | 0,803 | **0,822** | 0,887 |
| Claims | 0,451 | 0,723 | 0,742 | 0,858 |
| ClaimsCut | 0,453 | 0,715 | 0,742 | 0,805 |
| GraphCut | 0,452 | 0,725 | 0,730 | 0,790 |
| LayerCut | 0,464 | 0,700 | 0,720 | 0,757 |
| FlatSum | 0,404 | 0,650 | 0,657 | 0,723 |
| CLAIMS | 0,390 | 0,620 | **0,615** | **0,675** |
| CLAIMS+Q | 0,330 | 0,578 | 0,620 | 0,722 |
| PassagesCut-Q | 0,494 | 0,765 | 0,787 | 0,837 |
| CLAIMS+Top1 | 0,477 | 0,798 | – | – |
| Mention-Hop | 0,496 | 0,818 | – | – |

**Chú thích phải có:** NoRerank là 5 đoạn chưa xếp lại; CLAIMS+Top1 là bản tóm tắt kèm đoạn hạng 1; "–" là không chạy trên 200 câu mới, hoặc không chấm sufficiency; PassagesCut-Q cắt theo độ dài bản tóm tắt có câu hỏi; Passages dao động 0,810–0,818 và CLAIMS 0,620–0,625 trên test giữa các lượt chạy lại.

**Các cột chuyển xuống Appendix B** (tỉ lệ ĐÚNG)

| Cấu hình | 200 mới | 200 mới, 14B viết | 200 mới, Llama | Hai bài, gold-pair (120) | ViHERMES (160) |
|---|---|---|---|---|---|
| Passages | 0,885 | 0,890 | 0,865 | 0,708 | 0,700 |
| PassagesCut | 0,860 | 0,875 | 0,875 | 0,700 | 0,663 |
| Claims | 0,780 | 0,835 | – | 0,608 | – |
| ClaimsCut | 0,795 | – | – | 0,358 | – |
| GraphCut | 0,740 | – | 0,770 | 0,417 | 0,506 |
| LayerCut | 0,760 | – | – | 0,408 | – |
| FlatSum | 0,670 | – | – | 0,325 | – |
| CLAIMS | 0,605 | 0,725 | 0,580 | 0,358 | 0,406 |
| CLAIMS+Q | 0,705 | – | – | – | – |
| PassagesCut-Q | 0,830 | – | – | – | – |

Ghi chú: cột 14B là 14B viết claim, triple, tóm tắt, 7B trả lời; Passages ở cột này là sinh lại trên cùng ngữ cảnh (lệch 1 câu), PassagesCut khác cột trước vì giới hạn tính theo bản tóm tắt của 14B. CLAIMS+Q: test và 200 câu mới lệch chiều nhau so với CLAIMS, nên thân bài chỉ nêu số gộp. Cột gold-pair: hai đoạn vàng được đặt đầu, nên PassagesCut ở đó **không** phải phép thử của reranker.

**Bảng ở Appendix B: khoảng cách chia theo sufficiency** (bản 4 để trong thân bài; các số chính đã nằm ở 6.2)

| Đoạn thô → tóm tắt | 600 câu: số câu | Đóng góp (điểm) | Hai bài 120: số câu | Đóng góp (điểm) |
|---|---|---|---|---|
| đủ → **không đủ** | 173 | **−14,5** | 75 | **−30,0** |
| đủ → đủ | 398 | −6,3 | 41 | −3,3 |
| không đủ → không đủ | 22 | −1,2 | 4 | −1,7 |
| không đủ → đủ | 7 | 0 | 0 | 0 |
| **Tổng** | 600 | **−22,0** | 120 | **−35,0** |

Các dòng đã làm tròn nên cộng lại có thể lệch 0,1. Theo bộ chấm tự động: 173/571 ngữ cảnh đủ bị mất = 30%.

---

## 6. Phản biện dễ gặp và câu trả lời

| Câu hỏi | Trả lời |
|---|---|
| "Kết quả ngược bài gốc, chắc cài sai?" | Không loại trừ hoàn toàn, đưa vào Limitations. Giảm nghi ngờ: ở 301/375 câu một bước, claim chứa đáp án được tách và vào top-10; 165 câu trong đó bị loại khỏi gốc theo đúng luật láng giềng của bài gốc; Llama làm lại mọi bước cho cùng khoảng cách. Thiết lập cũng khác nhiều (6.1) |
| "Bài gốc đã so với đoạn thô rồi" | Có: HyDE và MedRAG. Nhưng cắt theo cửa sổ ngữ cảnh, không theo độ dài bản tóm tắt; và ở đó đoạn thô chỉ hơn không ngữ cảnh khoảng 1 điểm |
| "Ross et al. đã kết luận rồi?" | Họ đổi một biểu diễn mỗi lần và thấy retention quyết định. Nhóm nối sáu thao tác, đo từng bước, và cho thấy khi bằng chứng còn thì model vẫn có thể lấy nhầm ý gần giống |
| "Thua chỉ vì tóm tắt ngắn hơn?" | Không: đoạn cắt không dài hơn bản tóm tắt vẫn hơn 20,7 điểm (L18). Claims dài hơn PassagesCut mà vẫn kém 8,0 điểm |
| "Đối chứng cắt ngắn ăn may vì đoạn đúng đứng đầu?" | Có phần đó, và báo cáo nói thẳng: trên 464 câu mới có đoạn đúng ở hạng 2–5, đoạn cắt không hơn CLAIMS, nhưng đoạn đủ vẫn hơn 7,3 điểm (L38). Trên ViHERMES, ở 75 câu có đoạn nhiễu xen trước bằng chứng, nó vẫn hơn CLAIMS 0,587 so với 0,373 (9/25, p 0,009) |
| "Ngữ cảnh ngắn thì tóm tắt làm gì?" | Đúng, đó là phạm vi của kết luận; chưa thử tài liệu dài vượt cửa sổ |
| "Mention-Hop hơn chỉ vì đưa nhiều đoạn hơn?" | Không: mười đoạn thường, dài hơn, chỉ đạt 0,308 so với 0,467 (L34) |
| "Judge chấm nhầm CLAIMS thì khoảng cách còn không?" | Còn: sửa một chiều, áp tỉ lệ lỗi của nhóm câu nhiều lỗi nhất cho mọi câu, vẫn 11,5 điểm (L35) |
| "Sao không đưa câu hỏi vào prompt tóm tắt?" | Đã thử, đặt trước: +0,5 điểm, đoạn cắt vẫn hơn 16,7 (L36). Chỉ thử một prompt, không chỉnh theo kết quả |
| "Bộ chấm sufficiency có tin được không?" | Người đã kiểm cả 113 câu mất bằng chứng trên test, xác nhận 85; câu được xác nhận vẫn chiếm phần lớn khoảng cách (L3, L4) |
| "Laitenberger et al. đã cho thấy đoạn gốc hơn RAPTOR rồi?" | Đúng, và được trích. Họ so cả hệ thống; nhóm mở từng bước, đo cả bằng chứng lẫn độ đúng |
| "Test đã dùng nhiều lần?" | Đúng; 200 câu mới chạy một lần, phép so đặt trước, cho cùng kết quả |
| "LLM chấm LLM?" | Có người chấm đối chiếu cả hai bộ chấm; chỗ không xác nhận được thì nói thẳng và hạ xuống mô tả; bộ chấm khác họ với model trả lời |
| "Sufficiency và judge cùng nhìn đáp án mẫu, có vòng tròn?" | Không hoàn toàn độc lập. Nhưng một nhãn chấm ngữ cảnh, một nhãn chấm câu trả lời, và L19, L28 cho thấy chúng tách nhau |
| "Model 7B nhỏ nên tóm tắt kém, model lớn hơn thì hết?" | Đã thử 14B viết: hơn 12,0 điểm, nhưng PassagesCut cùng giới hạn vẫn hơn 15,0 điểm; đổi cả model trả lời cũng không thu hẹp thêm (L31, L32). Chưa thử lớn hơn 14B, ghi ở Limitations |
| "Vậy lỗi ở bước nào?" | Không có một bước duy nhất. Hình 2 cho giá của từng bước |
| "Có phải do tiếng Việt?" | Không kết luận được, vì không có đối chứng tiếng Anh |
| "Mention-Hop có khác Jonah et al. không?" | Cùng ý lấy thêm qua thực thể, và cùng mẫu kết quả; được trích. Nhóm bỏ hẳn bước dựng đồ thị mà vẫn tìm ra bài ẩn. Đây là phần phụ của báo cáo |
| "Có nghiên cứu cho thấy claim hơn tài liệu thô?" | Có (Wang, TREC 2026), với câu trả lời dài và model lớn. Kết luận của nhóm giới hạn ở câu trả lời ngắn, model không quá 14B |
| "Đóng góp là kết quả âm?" | Là chẩn đoán có định lượng, kèm quy tắc dùng được và dữ liệu |

---

## 7. Việc cần làm

| Mã | Việc | Bắt buộc |
|---|---|---|
| W1 | Tuấn duyệt bản 9 của dàn ý | Xong 28/12 |
| W2 | Vẽ Hình 1, Hình 2 (dữ liệu ở mục 5) | Có |
| W3 | Lấy BibTeX từ nguồn chính thức cho các bài ở mục 8 | Có |
| W4 | Đổi title trong `report/main.tex` theo 1.1 | Xong 28/12 |
| W5 | Viết báo cáo theo mục 4, kiểm 4 trang sau mỗi mục | Có, hạn nộp 07/01/2027 |
| W6 | Đóng gói code, dữ liệu, notebook lên Drive, mở quyền xem, thử link ở chế độ ẩn danh | Có |
| W8 | Điền họ tên đầy đủ, MSSV, trường vào `report/main.tex` | Xong 28/12 |
| W7 | Nhóm xác nhận có dữ liệu đồ án giữa kỳ dùng lại được không (xem mục 9) | Nên |

Thực nghiệm và chấm tay đã xong: `docs/giai_doan_6/README.md`, 5.2 và 5.3; `docs/giai_doan_6(2)/README.md`, 2.4 và 3.6; `docs/giai_doan_6(3)/README.md`, mục 11.

## 8. Tài liệu cần trích dẫn

- **Đề tài và dữ liệu:** Guan et al., ACL 2026 (`2026.acl-long.743`); ViMedAQA, Tran et al., ACL SRW 2024 (`2024.acl-srw.31`); ViHERMES (2602.07361).
- **Tóm tắt, đồ thị:** RAPTOR (2401.18059); GraphRAG (2404.16130); SiReRAG; RAG vs. GraphRAG (2502.11371); Nishida (`2026.tacl-1.29`); NavTree (2610.06902); Gong (2611.25151); Laitenberger (2506.03989).
- **Biến đổi và mất bằng chứng:** Ross (2605.30790); An (2601.00821); KEEP-Bench (2610.26827); Łajewska (2503.19114); Panthi (2606.21807); RECOMP (2310.04408); Wang (2612.12984); Sokolov (2612.22551); Joren (2411.06037); Zarrinkia (2603.14045).
- **Y khoa:** Caruzzo (2607.09349); Nourbakhsh (2606.04127).
- **Truy xuất nhiều bước, lấy thêm qua thực thể:** Jonah (2607.16604); IRCoT (2212.10509).
- **Model và công cụ:** Qwen2.5 (2412.15115), trang model bản AWQ 7B và 14B; Llama 3.1 và trang model bản AWQ; bge-m3 (2402.03216); bge-reranker-v2-m3; vLLM (2309.06180); BM25; RRF; UPGMA; ROUGE; BLEU; BERTScore; LLM-as-a-judge (2306.05685); McNemar; Holm; Cohen's kappa; trang model Gemini 3.5 Flash-Lite và Claude Opus 5.5.
- **Nếu còn chỗ:** 2506.05690, 2506.06331 (đánh giá GraphRAG); 2609.37469; F-GraphRAG; MuSiQue (2108.00573).

Không gõ BibTeX từ trí nhớ. **Chốt lại 29/12 (Tuấn):** chỉ trích thứ nhóm đã dùng và bài liên quan trực tiếp, nên báo cáo còn 33 tài liệu; danh sách trên là danh sách ứng viên. Đã bỏ mục Further Related Work ở Appendix. Thêm scikit-learn (KMeans khi tóm tắt một tầng quá 2.000 token). Mọi mục phải đọc được toàn văn miễn phí: McNemar (1947) và Holm (1979) chỉ có bản trả phí nên thay bằng Dror et al. 2018 (`P18-1128`) và 2017 (`Q17-1033`); link các bài ACM, Springer, Now, Nature trỏ sang bản arXiv, ACL Anthology hoặc bản của tác giả.

## 9. Đối chiếu yêu cầu giảng viên

Nguồn: `docs/LM-code_requirements.md`, phần I và III. Mọi yêu cầu bắt buộc đều nằm trong thân bài, không ở Appendix.

| Yêu cầu | Ở đâu trong báo cáo |
|---|---|
| Phát biểu, mục tiêu, ý nghĩa bài toán | Mục 1 đoạn 1, mục 2 |
| Phạm vi, và nội dung ngoài phạm vi | Mục 2 |
| Đầu vào, đầu ra, ràng buộc | Mục 2 |
| Ví dụ vào / ra; hình minh họa | Hình 1 |
| Đọc hiểu bài toán mà chưa cần Method | Mục 2 đứng trước, tự định nghĩa ký hiệu |
| Nguồn, quy mô, đặc điểm dữ liệu | Mục 5 |
| Chia train/dev/test | Mục 5, nói rõ không huấn luyện nên không dùng train |
| Tiền xử lý; vấn đề chất lượng dữ liệu | Mục 5 (chia đoạn; 106/500 câu lỗi, tập sạch) |
| Trình bày được phương pháp; sơ đồ kiến trúc | Mục 4, Hình 1 |
| Khác biệt so với hệ thống tham khảo, có lý do | Mục 4 |
| Ít nhất một baseline | NoContext, NoRerank, Passages, PassagesCut |
| Độ đo tự động phổ biến | ROUGE-L trong Bảng 1 và nhắc ở 6.1; BLEU-4, BERTScore ở Appendix |
| LLM-as-a-judge, chấm tay: tiêu chí và quy trình | Mục 5: tiêu chí ĐÚNG, định nghĩa đủ, tên model, có người chấm đối chiếu theo cùng tiêu chí, không thấy nhãn máy |
| Phân tích định lượng, ablation | 6.1–6.4, Bảng 1, Hình 2 |
| Phân tích định tính: làm tốt, sai, ca khó, error analysis | 6.5 (ca CLAIMS làm tốt, một ca gán nhầm, một ca khó) và Hình 1 (ca mất bằng chứng) |
| Thảo luận nguyên nhân | Mỗi đoạn mục 6 có một câu nguyên nhân |
| Hạn chế | Mục 7, bốn ý |
| Hướng phát triển xuất phát từ kết quả | Mục 7, mỗi ý trỏ một kết quả |
| Đóng góp nêu ở cuối Introduction | Mục 1 |
| Phương pháp đề xuất | Mục 8 |
| Data, source code, notebook | Mục 9, link Drive |
| Trích dẫn mọi dataset, model, code, thư viện | Mục 8 của dàn ý |
| ACL Short Paper, tiếng Anh, tối đa 4 trang, không đổi định dạng | Mục 4 của dàn ý |

**Điểm cộng**

| Điểm cộng | Có | Nêu ở đâu |
|---|---|---|
| Dữ liệu tiếng Việt | ViMedAQA, ViHERMES, câu hai bài | Abstract, mục 5 |
| Dữ liệu liên quan đến Việt Nam | youmed.vn; quy định y tế Việt Nam | Abstract, mục 2, mục 5 |
| Tự xây dữ liệu | 180 câu hai bài, nhãn lỗi 500 câu | Đóng góp thứ ba, mục 5 |
| Dùng lại, mở rộng dữ liệu đồ án giữa kỳ | **Chưa có.** Trong repo không có gì từ đồ án giữa kỳ | W7: nếu dữ liệu giữa kỳ có liên quan thì nêu một câu; không liên quan thì bỏ, không gán ghép |

**Tái lập số:** `python -m scripts.analyze_gd6` (gồm khối X cho L27–L29), `scripts.analyze_depth`, `scripts.analyze_robustness`.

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

Trúng cách đọc thứ ba: giảm ở A1 → A2, không giảm thêm có ý nghĩa ở A2 → Full. Hệ quả: giữ hướng và tên bài, **bỏ** mọi câu quy lỗi cho cấu trúc nhiều tầng, và nêu thêm phần mất ở bước tách claim. "Không có ý nghĩa" không chứng minh hai cách tóm tắt ngang nhau. Lúc đó bộ chấm chưa được người kiểm trên A1 và A2; sau đó có W3 (mục 11) và H3 (L25).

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

*Cập nhật 28/12: người đã chấm nốt, tổng 85/113 xác nhận (GĐ6(3), 11.4). Dùng số đó, không dùng ước lượng 76 [59, 90] dưới đây.*

| Máy nói | Người xác nhận | KTC 95% Wilson |
|---|---|---|
| `KHONG_DU` (câu bị mất) | **27/40 = 0,675** | [0,520, 0,799] |
| `DU` | 11/12 = 0,917 | [0,646, 0,985] |

- **Đạt, vừa đúng mức tối thiểu 27/40.** Giữ L3. Số câu mất hiệu chỉnh: 113 × 0,675 = **76** [59, 90], tức **20%** [16%, 24%] của 379 ngữ cảnh đủ, thay cho 30% của máy. Báo cả hai số.
- **Không vững ở sát ngưỡng:** 5 câu người chấm ghi "phân vân" (4 `DU`, 1 `KHONG_DU`). Đổi hết về một phía thì kết quả là 26/40 (không đạt) tới 31/40.
- **13 câu người đổi thành `DU`:** phần lớn do đáp án mẫu quá chung hoặc máy đòi đúng từng chữ (ví dụ "viên nén" mà không có chữ "đường uống").
- **Khớp với độ đúng (mô tả, tính sau):** ở 27 câu người nói mất, B2 đúng 25, Full đúng 8. Ở 13 câu người nói còn đủ, cả hai đều đúng 9. Toàn bộ chênh lệch của mẫu nằm ở các câu người xác nhận là mất; phần đóng góp hiệu chỉnh cho L4 là khoảng 12,0 điểm [7,8, 16,2] trong 19,5.
- **Chưa hiệu chỉnh được (tính đến 21/12):** multi-hop (65%) và mức mất từng bước ở L16 vẫn là số của máy, có thể cũng bị phóng đại. *Cập nhật 26/12:* multi-hop đã được xác nhận 40/40 (L23); bước tách claim chỉ 14/30 (L25). Trong báo cáo phải ghi rõ "theo bộ chấm tự động".

### Lỗi lệch câu của bộ chấm (phát hiện 21/12)

Khi chấm theo lô, Gemini có lúc gán ý chính của câu này cho câu khác. Dò bằng độ trùng từ giữa ý chính và câu hỏi, đáp án, rồi đọc lại mục nghi ngờ, trên test thấy 4 mục ở A2 (`disease_8842`, `drug_7819`, `medicine_9073`, `drug_704`) và 2 ở Full (`disease_8842`, `medicine_35`). Bỏ cả 5 câu (còn 395): P(đủ) 0,947 → 0,846 → 0,706 → 0,676; B2 → Full 112/5; A2 → Full p 0,19 trước Holm. **Kết luận không đổi.** Trong mẫu W3b, bỏ `medicine_35` thì còn 27/39. Multi-hop có thêm 2 mục B2g đã đọc lại và đúng là lệch (`mhf_156` dev, `mhf_131` eval); `mhf_131` là 1 trong 120 câu eval, không đổi được kết luận 75/0. Không chấm lại, giữ số gốc; báo cáo nêu ở Limitations.
