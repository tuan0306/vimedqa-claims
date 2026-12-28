# Giai đoạn 7: Hướng đi và dàn ý chi tiết của báo cáo

**Trạng thái:** bản 8 (28/12/2026), thêm kết quả GĐ6(3). **Chờ Tuấn duyệt** (bản 7 Tuấn duyệt 27/12). Tên bài giữ như bản Tuấn duyệt 21/12. Chưa viết báo cáo; chỉ bắt đầu khi Tuấn bảo.

**Đọc nhanh:** mục 1 (hướng đi), mục 4 (dàn ý từng phần), mục 9 (đối chiếu yêu cầu giảng viên), mục 7 (việc còn lại). Mục 10–12 là nhật ký kiểm cũ, chỉ để tra nguồn.

**Đổi so với bản 7 (bản 8).** Nguồn: `docs/giai_doan_6(3)/README.md`, mục 11.

| Chỗ | Bản 7 | Bản 8 |
|---|---|---|
| Prompt tóm tắt không có câu hỏi | Nêu là khả năng, chưa thử (L33) | Đã thử, đặt trước: không giúp CLAIMS (+0,5 điểm), PassagesCut-Q vẫn hơn 16,7 điểm (L36). Thêm vào Abstract, 6.1, 6.3, Bảng 1; bỏ khỏi hướng phát triển |
| Khi đoạn đúng không đứng đầu | 100 câu, khám phá (L27) | 464 câu mới, đặt trước (L38): Passages vẫn hơn CLAIMS 7,3 điểm; PassagesCut thì **không** hơn. Quy tắc "cắt theo hạng" gắn chặt với điều kiện hạng 1 |
| Số câu mất bằng chứng do người xác nhận | Suy từ mẫu: 76 [59, 90] | Đã kiểm cả 113 câu: 85 (75%); 11,3 trong 19,5 điểm trên test |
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

**Tên đề xuất:** *Sufficient In, Insufficient Out: Auditing Multi-Level Summarization on Local Knowledge Graphs for Vietnamese Medical QA*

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

**(5) Kết quả ngược với bài gốc, và có một cách giải thích đáng bàn.** Trung bình 8 tập không phải validation ở Bảng 13 của họ (nhóm tự tính, không trọng số): không ngữ cảnh 51,0; đoạn thô (HyDE) 52,1; claim 51,6; CLAIMS 62,8. Đoạn thô ở đó gần như không giúp model. Ở nhóm, đoạn thô đưa 0,313 lên 0,815. Cách hiểu: tóm tắt có chỗ để giúp khi model chưa dùng được đoạn thô, và chỉ còn làm mất khi đoạn thô đã dùng được. Đây là **khả năng**, nhóm không có thí nghiệm riêng.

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
| Người xây hệ RAG | Quy tắc: vừa cửa sổ thì **giữ nguyên** đoạn thô; phải ngắn hơn thì **cắt theo hạng**, chỉ khi tin reranker xếp đúng đoạn lên đầu; thiếu bằng chứng thì **lấy thêm**, đừng tóm tắt | L18, L27, L38, L10 |
| Người trả tiền GPU | CLAIMS khoảng 90 lời gọi LLM mỗi câu, cắt ngắn không thêm lời gọi nào | L15 |
| Người đánh giá GraphRAG | Báo sufficiency và một baseline cắt ngắn cạnh faithfulness; bộ chấm và phép kiểm ghép cặp dùng lại được | L3, L8, L28 |
| Người làm QA tiếng Việt | 180 câu multi-hop (120 câu eval có người kiểm), 200 câu mới, nhãn lỗi của 500 câu ViMedAQA, code | Mục 5 của báo cáo |

### 1.6 Tên cấu hình

Báo cáo chỉ dùng tên ở cột đầu. Mã nội bộ để tra file.

| Tên trong báo cáo | Mã | Ngữ cảnh đưa cho LLM |
|---|---|---|
| NoContext | B0 | không có |
| Passages-NoRerank | B1 | 5 đoạn, không rerank |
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

Bản 5 đọc lại bài gốc từ đầu tới hết phụ lục, đọc kĩ thân bài của Ross et al. và An. Các bài còn lại: đọc abstract và những đoạn chứa con số hoặc nhận định được dùng ở bảng dưới, trên bản toàn văn lấy ngày 26/12. Tìm web cùng ngày không thấy bài nào tách từng thao tác của một pipeline tóm tắt đồ thị, nhưng không vì thế mà viết "first".

**Câu định vị dùng trong báo cáo:** *"Prior work swaps one representation at a time and finds that lost evidence costs accuracy. We open a published multi-step graph pipeline, measure what each operation costs in evidence and in accuracy, and show that the two do not always move together."* Chỗ dựa chính là L19 (bằng chứng giảm, độ đúng không đổi); L28 chỉ là phụ.

**Ba điều nhóm được nói là phần mình thêm:**
1. Sổ cái từng thao tác **bên trong** một pipeline tóm tắt đồ thị đã công bố, gồm bốn ngữ cảnh trung gian không gọi LLM để tách riêng rút ngắn, chọn bằng đồ thị, xếp tầng, viết lại, chia tầng.
2. Chỗ sufficiency và độ đúng **không đi cùng nhau**: rõ ở L19 (đặt trước ở P(đủ)), gợi ý ở L28 (khoảng tin cậy sau hiệu chỉnh chạm 0). Tức giới hạn của cách giải thích "giữ được đáp án là đủ".
3. Kiểm trên câu hỏi mở tiếng Việt có người kiểm nhãn, kèm dữ liệu nhóm tự xây.

| Bài | Họ làm | Quan hệ với nhóm |
|---|---|---|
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
| Caruzzo et al., 2026 (2607.09349) | *Deceptive grounding*: gán bằng chứng của thuốc Y cho thuốc X mà vẫn qua phép kiểm faithfulness | `medicine_3101`: tóm tắt làm mất bằng chứng của X, còn lại của Y, model gán nhầm. Một ví dụ, không phải tỉ lệ |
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
| Mất bằng chứng **gây ra** phần lớn khoảng cách | Câu bị mất bằng chứng **chiếm** phần lớn: 14,5 trong 22,0 điểm theo bộ chấm tự động; trên test, câu người xác nhận chiếm 11,3 trong 19,5 (phép cộng, không phải nhân quả) |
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
| L38 | **Khi đoạn đúng ở hạng 2–5: đoạn đủ vẫn hơn CLAIMS, đoạn cắt thì không** | 464 câu mới, 464 bài. R1: CLAIMS 0,629 → Passages 0,703, **+7,3** [+2,4; +12,7], 59/93, p Holm 0,014. R2: CLAIMS → PassagesCut 0,610, −1,9 [−6,9; +3,0], 77/68, p Holm 0,51. R3: Passages → PassagesCut −9,3 [−13,1; −5,4], 69/26, p Holm < 0,0001. Mô tả: hạng 2 (299 câu) R1 +11,4; hạng 3–5 (165 câu) R1 0,0 (29/29), R2 −9,1 (34/19) | Đặt trước (R1–R3) | như trên, khối R |

**Bản B2 nào:** trên test, B2 chính thức là 0,815, bản sinh lại cùng lượt với cấu hình GĐ6 là 0,810. Mọi số "600 câu" và mọi phép so với B2cut dùng bản sinh lại; L1 và Bảng 1 dùng bản chính thức. A1, A2 trên test là bản cũ. Phép so với Mention-Hop dùng bản sinh cùng lượt với nó: 0,818 trên test, 0,242 trên câu hai bài.

**Đã thử và không dùng:** điểm reranker (hạng 1, hoặc khoảng cách hạng 1 và 2) không báo được lúc nào cắt ngắn an toàn. Hai tín hiệu cho hướng trái nhau, và chênh B2 → B2cut ở nhóm khoảng cách thấp không có ý nghĩa (28/19, p 0,24). Vì vậy quy tắc ở 1.5 nói theo điều kiện, không đưa ngưỡng.

**Không phải do model thứ hai bị cắt khi tách claim:** Llama có 145/986 lượt tách claim chạm giới hạn, nhưng claim của nó phủ từ của đoạn tốt hơn Qwen (0,851 so với 0,746; GĐ6, 4.4).

**Không phải do cài đặt cắt cụt.** Câu có ít nhất một bản tóm tắt không kết thúc bằng dấu câu (63 câu): còn đủ 0,698; câu không có (316): 0,703. Bước nén KMeans chỉ chạm 6 câu đủ trên test.

**Không chỉ do câu xa gốc vốn khó hơn (multi-hop).** Với đoạn thô, câu có claim ngoài cây đúng 0,778, câu có claim ở gốc đúng 0,750; sau tóm tắt là 0,278 và 0,562. Riêng tầng 2+ khó hơn sẵn (0,538). Trên test thì độ khó có lệch (0,875 / 0,833 / 0,667), nên không dùng test để nói về độ sâu.

**L6 bền với cách định nghĩa:** đổi cách phá hòa, hoặc chỉ giữ claim phủ ≥ 0,5 đáp án, thì tầng 2+ và ngoài cây trên multi-hop vẫn ở 0,10–0,22, gốc vẫn 0,85–0,91. Trên test, tầng 2+ chỉ có 12 câu nên không nói gì về nó. Mốc 20 claim ở L7 chọn sau khi xem số liệu, phải ghi rõ.

---

## 4. Dàn ý từng phần

**Cách viết về chấm tay (Tuấn chốt 26/12):** chỉ viết là *có người chấm đối chiếu*, và chỉ ở chỗ cần. Không nêu số người, số mục, kappa hay mức đồng ý, ở cả thân bài và Appendix. Vẫn phải có tiêu chí chấm (giảng viên yêu cầu). Số chi tiết nằm ở `docs/giai_doan_6/` và mục 3, 10–12 của file này.

**Cách viết về hạn chế (Tuấn chốt 26/12): không phơi điểm yếu quá mức.** Mỗi hạn chế nói một lần, một câu, ở đúng một chỗ; chi tiết phụ xuống Appendix; không tự hạ mình ở Abstract, Introduction và Conclusion. Ranh giới: vẫn ghi điều gì mà thiếu nó người đọc sẽ hiểu sai một con số trong bài. Vì vậy số nào người chấm đã hiệu chỉnh thì báo số hiệu chỉnh, không báo số máy cao hơn.

Giới hạn 4 trang, chỉ trừ References. **Ngân sách khoảng 1.820 từ**, cộng Hình 1 (hai cột, cao 5 cm), Hình 2 (một cột, cao 4,5 cm) và Bảng 1. Ngân sách tính cả trích dẫn trong dòng. Đã dàn thử bằng chữ độn trên template ACL: xem dòng cuối mục này. Thứ tự và tên mục theo yêu cầu giảng viên.

### Abstract (khoảng 145 từ)

> CLAIMS answers biomedical questions from multi-level summaries of a local knowledge graph instead of retrieved passages, but its evaluation does not ask whether the summaries still contain the evidence. We re-implement it for open-ended Vietnamese medical QA and audit it operation by operation, automatically labeling each intermediate context as sufficient or not. On 600 ViMedAQA questions with fixed retrieval, summaries lower accuracy from 83.5% to 61.5%, while passages truncated to at most the summary length keep 82.2%. The gap recurs with a second LLM and on Vietnamese healthcare regulations; neither a 14B writer nor showing the question to the writer closes it. Questions that lose their evidence account for most of it. When the gold passage ranks second to fifth, full passages still win, but truncated ones do not. On 120 two-article questions we built, retrieving passages of mentioned entities raises accuracy from 24.2% to 46.7% without a graph.

Có đủ năm ý giảng viên đòi: bài toán, phương pháp, dữ liệu, thực nghiệm, kết quả.

### 1. Introduction (225 từ)

1. **Mở bằng một câu hỏi thật:** "điều trị nấm nhẹ bằng Comozol bao lâu". Cùng 5 đoạn nguồn, đoạn thô cho "1 tuần" (đúng), tóm tắt nhiều tầng cho "3 đến 4 tuần". Trỏ Hình 1. Sai thời gian dùng thuốc là lý do bài toán đáng quan tâm.
2. **Khoảng trống:** CLAIMS đo faithfulness, relevancy, source diversity cho bản tóm tắt, không đo sufficiency; mới thử trên trắc nghiệm tiếng Anh, và tác giả nêu câu hỏi mở là hạn chế.
3. **Câu hỏi nghiên cứu:**
   - **RQ1.** Tóm tắt nhiều tầng có hơn đoạn thô, và hơn đoạn thô cắt ngắn, trên QA y khoa tiếng Việt câu hỏi mở không?
   - **RQ2.** Mỗi thao tác làm mất bao nhiêu bằng chứng, và mất bằng chứng giải thích được bao nhiêu phần khoảng cách?
   - **RQ3.** Khi truy xuất thiếu bằng chứng, cái gì giúp, và có cần đồ thị không?
4. **Đóng góp (3 gạch, mỗi gạch tối đa 2 dòng):**
   - Sổ cái từng thao tác của một pipeline tóm tắt đồ thị đã công bố, có đối chứng cắt ngắn, phép so chính đặt trước khi chạy.
   - Phân rã khoảng cách: phần lớn rơi vào câu mất bằng chứng; hai cách sửa hiển nhiên (model viết lớn hơn, prompt có câu hỏi) không xóa được; và phân loại vì sao bản tóm tắt vẫn gây sai khi bằng chứng còn.
   - Dữ liệu tiếng Việt: 180 câu hỏi hai bài, 200 câu mới, 464 câu có đoạn đúng ở hạng 2–5, nhãn lỗi của 500 câu ViMedAQA; và Mention-Hop.

### 2. Problem Description (140 từ + Hình 1)

Phải đọc được mà chưa cần phần Method.

- **Phát biểu và ý nghĩa:** trả lời câu hỏi y khoa tiếng Việt từ một kho bài đóng; câu trả lời phải dựa trên kho.
- **Đầu vào:** câu hỏi *q*, kho *D* gồm 2.665 bài youmed.vn. **Đầu ra:** 1–3 câu tiếng Việt. **Ràng buộc:** chỉ dùng ngữ cảnh được cấp, LLM 7–14B chạy trên GPU miễn phí.
- **Hình thức:** *P(q)* là 5 đoạn truy xuất; *T* là phép biến đổi ngữ cảnh; *a = LLM(q, T(P))*. Báo cáo chỉ thay *T*.
- **Định nghĩa đủ:** *T(P)* đủ nếu chứa ý chính của đáp án mẫu, gắn đúng đối tượng được hỏi, và không có câu nói ngược lại về chính đối tượng đó (danh sách: ít nhất nửa số mục; câu hai bài: thêm câu nối tới thực thể ẩn).
- **Ngoài phạm vi:** tư vấn lâm sàng, cập nhật kiến thức y khoa, huấn luyện model.
- **Ví dụ vào / ra và hình:** Hình 1.

### 3. Related Work (140 từ, 3 đoạn, viết theo ý)

1. **Tóm tắt và đồ thị trong RAG:** RAPTOR, GraphRAG, SiReRAG, CLAIMS; RAG vs. GraphRAG; Nishida; NavTree và Gong (cấu trúc để tìm, nguyên văn để đọc); Laitenberger (đoạn gốc hơn RAPTOR ở cùng ngân sách).
2. **Biến đổi ngữ cảnh làm mất gì:** RECOMP, Łajewska, KEEP-Bench, Ross, An; Panthi là kết quả ngược chiều. Khác biệt: họ đổi một biểu diễn mỗi lần.
3. **Lỗi do ngữ cảnh hay do model:** Joren, Zarrinkia. Kết bằng câu định vị ở mục 2.

### 4. Method (195 từ)

- **CLAIMS cài lại:** tách claim (hai lượt) → mỗi claim một triple → gộp thực thể (UPGMA 0,8) → rerank, lấy 10 claim → **xếp lại 10 claim theo điểm bản tóm tắt thử của láng giềng 1 bước** → bỏ claim là láng giềng của claim đã giữ, còn lại là *gốc* → tóm tắt từ tầng ngoài vào gốc; **prompt tóm tắt không có câu hỏi, như bài gốc**; CLAIMS+Q là bản có câu hỏi (một vế). Hình 1 là sơ đồ kiến trúc.
- **Khác bài gốc** (một câu cho mỗi ý): prompt tiếng Việt có neo tiêu đề bài; Qwen2.5-7B thay Mistral-7B; câu hỏi mở thay trắc nghiệm; một kho thay bốn; không viết lại câu hỏi hay HyDE vì Recall@10 mức bài đã 98,2%. Tự cài lại vì link code của bài không truy cập được.
- **Sáu thao tác:** Passages → Claims → ClaimsCut → GraphCut → LayerCut → FlatSum → CLAIMS. Bốn cấu hình có chữ *Cut* không gọi LLM để dựng ngữ cảnh, và cắt mỗi câu theo L = min(độ dài FlatSum, độ dài CLAIMS).
- **Đối chứng:** PassagesCut giữ đoạn theo hạng tới khi đủ L.
- **Bộ chấm sufficiency:** Gemini 3.5 Flash-Lite thấy câu hỏi, đáp án mẫu, ngữ cảnh; không thấy câu trả lời hay tên cấu hình. Model chép bằng chứng cho từng ý, luật cố định ra nhãn.
- **Mention-Hop:** tìm tên bài khác được nhắc trong claim của 5 đoạn, thêm 3 đoạn điểm rerank cao nhất vào sau 5 đoạn gốc.

### 5. Experimental Setup (315 từ; bản nháp cũ 340 từ, phải bớt)

- **ViMedAQA** (Tran et al., 2024): 44.313 câu, câu hỏi do Gemini 1.0 sinh rồi người kiểm, CC BY-NC 4.0. Không huấn luyện nên không dùng train. Dev: 100 câu val để chỉnh prompt; test: 400 câu, 100 mỗi chủ đề (bộ phận cơ thể, bệnh, thuốc, dược liệu); **200 câu mới** từ split test, mỗi cấu hình chạy một lần. Tổng 600 câu. **464 câu nữa** từ split test và validation, chọn chỉ theo điều kiện đoạn đúng ở hạng 2–5, mỗi bài một câu; báo riêng, không gộp vào 600.
- **Tiền xử lý:** 2.665 bài chia theo mục, đoạn 1.200 ký tự gối 200, ra 29.322 đoạn; chuẩn hóa Unicode.
- **Chất lượng dữ liệu:** nhóm rà tay 500 câu val và test, 106 câu có lỗi (đáp án không có trong bài, câu hỏi mơ hồ…). Tập sạch 316 câu test cho cùng kết luận.
- **Hai bài (tự xây):** 180 câu do Claude Opus 5.5 sinh từ cặp bài, lọc để bài thứ hai không lọt top-5; chia 60 dev / 120 eval; tập eval có người kiểm.
- **ViHERMES** (Nguyen et al., 2026): 160 câu về quy định y tế Việt Nam, ngữ cảnh cho sẵn, không đo truy xuất.
- **Model:** Qwen2.5-7B-Instruct AWQ; Llama 3.1 8B AWQ làm lại mọi bước, và Qwen2.5-14B-Instruct AWQ thay phần viết (claim, triple, tóm tắt), đều trên 200 câu mới; BM25 + bge-m3, RRF, bge-reranker-v2-m3; vLLM, greedy, seed 42, 2 × T4.
- **Độ đo:** ROUGE-L (tự động, Bảng 1; BLEU-4, BERTScore ở Appendix) và **tỉ lệ ĐÚNG** do Gemini 3.5 Flash-Lite chấm. Tiêu chí ĐÚNG: có ý chính của đáp án mẫu (danh sách: ít nhất nửa số mục) và không mâu thuẫn; trúng một phần tính 0. Có người chấm đối chiếu theo cùng tiêu chí, không thấy nhãn máy và tên cấu hình.
- **Bộ chấm sufficiency:** có người chấm đối chiếu theo cùng định nghĩa đủ ở mục 2. ViHERMES chỉ báo tỉ lệ ĐÚNG, không báo P(đủ).
- **Thống kê:** McNemar chính xác, Holm trong từng nhóm phép so đặt trước, CI bootstrap 95%. Nhãn Passages, Claims, FlatSum, CLAIMS trên 400 câu test đã biết trước khi đặt nhóm phép so từng bước: nửa câu. Phép so khám phá đánh dấu bằng một kí hiệu, không giải thích lại.

### 6. Results and Analysis (485 từ, phần quan trọng nhất)

Chia khoảng 155 / 90 / 75 / 60 / 105 từ cho năm mục con.

Mỗi đoạn mở bằng một câu kết luận in đậm, tiếp theo là số, rồi **nguyên nhân**.

**6.1 Cutting beats summarizing (RQ1).** Bảng 1.
- 600 câu: CLAIMS 0,615, PassagesCut 0,822, Passages 0,835 (L18). Lặp lại ở câu mới, Llama (0,580 so với 0,875), ViHERMES (0,406 so với 0,663) (L21); số của hai tập sau nêu trong chữ vì không còn cột ở Bảng 1. Thêm đoạn hạng 1 vào tóm tắt lấy lại gần hết (0,798) nhưng chỉ ngang PassagesCut (L13).
- **Thêm câu hỏi vào prompt tóm tắt (đặt trước, L36), hai câu:** CLAIMS+Q 0,620, không cải thiện; PassagesCut-Q cùng giới hạn 0,787. Nguyên nhân (L37, theo bộ chấm): bản tóm tắt nói ngược đáp án tăng từ 4 lên 60 câu, vì model viết trả lời luôn.
- **Điều kiện (đặt trước, L38), một câu:** đoạn đúng ở hạng 1 thì PassagesCut hơn CLAIMS 25,6 điểm (472 câu); trên 464 câu mới có đoạn đúng ở hạng 2–5, Passages vẫn hơn (0,703 so với 0,629) còn PassagesCut thì không (0,610). Phần hơn nằm ở hạng 2: ghi ở Appendix B.
- **Không chỉ do model nhỏ (đặt trước, L31):** 14B viết thay 7B đưa CLAIMS từ 0,605 lên 0,725, PassagesCut cùng giới hạn vẫn 0,875. Đổi cả model trả lời sang 14B không giúp CLAIMS thêm (0,715): một mệnh đề.
- **Ngược với bài gốc:** Bảng 13 của họ, CLAIMS hơn đoạn thô và hơn claim. Nêu cách giải thích ở 1.3 ý 5 như một khả năng, kèm các khác biệt: trắc nghiệm, bốn kho, Mistral.

**6.2 Most of the gap falls on questions that lost evidence (RQ2).**
- 173 câu mất bằng chứng chiếm 14,5 trong 22,0 điểm, 398 câu cả hai đều đủ chiếm 6,3 (bảng đủ ở Appendix B); lỗi chủ yếu là **thiếu** (118/129 trên test), theo bộ chấm. Người chấm đối chiếu cả 113 câu mất trên test: câu được xác nhận chiếm 11,3 trong 19,5 điểm. **Với model viết 14B** (một câu, mô tả): P(đủ) của CLAIMS lên 0,830, và phần thua ở câu mất bằng chứng giảm từ 20,0 còn 9,0 điểm, nên lợi ích của model lớn nằm ở chỗ giữ bằng chứng (L32).
- **Phần còn lại:** khi cả PassagesCut và CLAIMS đều đủ bằng chứng, CLAIMS vẫn kém **khoảng 5 điểm** sau khi người chấm đối chiếu (L28, đánh dấu khám phá). Nguyên nhân hay gặp nhất: model lấy nhầm một ý gần giống trong bản tóm tắt (Hình 1), rồi tới ý đúng viết chung chung hoặc nằm rời. Appendix B: số máy 13,1, cách hiệu chỉnh, KTC 95% [0,0; 10,2], kết quả câu hai bài.

**6.3 The ledger: no single step is to blame (RQ2).** Hình 2.
- Đặt trước: chỉ rút ngắn claim có ý nghĩa ở P(đủ) (−5,3), mà độ đúng không đổi. Chọn bằng đồ thị −1,5 và viết lại −3,3: không phát hiện được.
- Mô tả: độ đúng giảm ở tách claim (−9,3), viết lại (−6,3), chia tầng (−4,2). P(đủ) ở bước tách claim không nêu số trong chữ; ghi "chưa được người chấm xác nhận" một lần ở chú thích Hình 2.
- Câu hai bài: rút ngắn là lần rút lớn nhất, −40,0 điểm P(đủ) và −25,0 điểm ĐÚNG. Một danh sách xếp hạng chung dễ bỏ hẳn claim của một bài; đây là cách giải thích.
- Phần mất ở bước tóm tắt không chỉ do người viết không thấy câu hỏi: có câu hỏi, P(đủ) chỉ lên 0,722 so với 0,837 của đoạn cắt (L36, L37). Một mệnh đề.

**6.4 Missing evidence must be fetched (RQ3).** Mention-Hop 0,242 → 0,467 (120 câu hai bài, p Holm 0,0001), không đổi trên test (0,818). Không chỉ nhờ thêm chữ: mười đoạn xếp hạng thường, dài hơn, chỉ đạt 0,308 (L34, khám phá). Quét tên trong đoạn thô cho ứng viên tương đương quét claim (114 so với 112 trên 120), khớp tên nút đồ thị chỉ 46. (Tập thuận lợi cho khớp tên, 114/120 câu: nói ở Limitations, số ở Appendix C.)

**6.5 Error analysis.** 152 câu CLAIMS không đúng trên test: lỗi dữ liệu 53, truy xuất 5, tóm tắt làm mất 53, sinh câu trả lời 41. Bốn ca, mỗi ca một câu:
- **Làm đúng:** Hình 1, Passages và Claims.
- **Tự mâu thuẫn, nguy hiểm:** `drug_9595`. Nguồn cho dùng Dentanalgi khi cho con bú; lời khuyên không dùng thuộc về Dexlacyl. Tóm tắt vừa viết "có thể được sử dụng", vừa viết "không được khuyến nghị", và câu trả lời lặp lại cả hai.
- **Gán nhầm thực thể:** `medicine_3101`. Hỏi vỏ rễ cải trời, tóm tắt chỉ còn vỏ rễ núc nác, model trả lời thành phần của núc nác.
- **Ca khó, mất câu nối:** `mhf_127`. Quá liều Natrilix SR → suy hô hấp. Tóm tắt giữ "buồn ngủ là triệu chứng của suy hô hấp mạn tính" nhưng mất câu nối với quá liều. Người và máy cùng xếp là rời rạc.
- **Mention-Hop thất bại** (`disease_15617`, đoạn thêm làm lệch trọng tâm): Appendix.

### 7. Conclusion and Future Work (105 từ)

- Trả lời RQ1–RQ3, mỗi câu một câu (câu RQ1 nhắc: 14B thu hẹp nhưng không xóa, thêm câu hỏi không thu hẹp, và điều kiện hạng 1 của việc cắt), rồi quy tắc ở 1.5.
- **Limitations, bốn ý, mỗi ý một câu:** (1) bản cài lại chưa đối chiếu được với code gốc; (2) model viết và model trả lời không quá 14B, prompt có câu hỏi chỉ thử một bản; (3) nhãn ĐÚNG và nhãn đủ là nhãn tự động của Gemini, cùng họ với model sinh câu hỏi ViMedAQA, có người chấm đối chiếu; (4) câu hai bài do LLM sinh và thuận lợi cho khớp tên. Công suất phép so và độ khắt khe của bộ chấm sufficiency: Appendix.
- **Hướng phát triển, mỗi ý bám một kết quả:** báo sufficiency và baseline cắt ngắn khi đánh giá tóm tắt (L18, L28); chia ngân sách claim theo bài hoặc theo ý câu hỏi (L22); dùng cấu trúc để tìm, trả nguyên văn để đọc (L10, L20); trích nguyên văn thay vì viết lại khi đã biết câu hỏi (L37); thử tài liệu dài vượt cửa sổ, nơi đoạn thô không còn vừa; thử model viết lớn hơn 14B, vì khoảng cách đã hẹp lại khi tăng cỡ (L31).

### 8. Summarization of the Proposed Method (50 từ)

**Keep, cut, fetch:** giữ đoạn thô; cần ngắn thì cắt theo hạng; thiếu thì lấy đoạn của bài được nhắc tên. Phần lấy thêm (Mention-Hop) so thẳng với CLAIMS: 0,620 → 0,818 trên test, 0,183 → 0,467 trên câu hai bài (L30). Không gọi là "cải tiến CLAIMS nhờ đồ thị". Ghi rõ ba phần được thử riêng, chưa thử gộp cắt và lấy thêm.

### 9. Data, Source Code and Notebook (20 từ)

Link Google Drive; license CC BY-NC 4.0 của ViMedAQA.

### Appendix (không chứa nội dung bắt buộc)

A. Prompt. B. Bảng khoảng cách chia theo sufficiency, hiệu chỉnh theo người chấm, công suất phép so (thấy được hiệu ứng khoảng 5 điểm), độ tin cậy của bộ chấm sufficiency (gồm: bước rút ngắn claim chưa được người chấm riêng), độ nhạy của câu kết chính với lỗi judge (L35). Kết quả L36 tách test và 200 câu mới, FlatSum+Q; L38 tách hạng 2 và 3–5. Bảng đủ cấu hình: ba cột bỏ khỏi Bảng 1 (Llama, hai bài, ViHERMES), BLEU-4, BERTScore, tập sạch, Full-q, ngữ cảnh vàng, bốn phép so cũ trên test; bản 14B viết chia theo sufficiency và bản 14B trả lời (L32). C. Multi-hop 180 câu, Passages-10. D. Kiểm độ sâu trong cây (L6, L7). E. Tiêu chí chấm của judge, của bộ chấm sufficiency và của người chấm đối chiếu; phân xử nhãn lỗi có LLM hỗ trợ. F. Thêm ví dụ. G. Khai báo dùng AI.

**Phải khai ở Appendix hoặc trong bài:** ViHERMES cũng do LLM sinh; dữ liệu của họ không ghi license riêng (repo `ura-hcmut/ViHERMES`, code MIT) nên nhóm không phát tán lại, chỉ dẫn link; Llama và bản 14B viết đều chạy trên cùng 200 câu mới, CLAIMS+Q chạy trên cùng 600 câu, nên không phải mẫu độc lập thêm.

**Dàn thử (chữ độn, template ACL, tính theo số trang PDF):**

| Cấu hình | Kết quả |
|---|---|
| 1.900 từ + 2 hình + Bảng 1 + Bảng 2 | tràn sang trang 5 |
| 1.750 từ + 2 hình + Bảng 1 + Bảng 2 | vừa 4 trang |
| 1.890 từ + 2 hình + Bảng 1 (bản 5) | vừa 4 trang |
| **1.875 từ + 2 hình + Bảng 1 có cột 14B (bản 6, chọn)** | **vừa 4 trang, dư khoảng 3 dòng; thử ba cách chia từ đều vừa** |
| 1.880–1.890 từ, như trên | lúc vừa, lúc tràn, tùy hình và bảng rơi vào đâu (1 trong 4 cách chia bị tràn) |
| 1.905 từ, như trên | tràn sang trang 5 |

Bản 6 dàn lại ngày 27/12 bằng Tectonic. Bảng 1 thêm cột nên tràn lề nếu giữ cách cũ; cách vừa khít: cỡ `\footnotesize`, `\tabcolsep` 2,4 pt, bỏ số 0 trước dấu thập phân, ba cột 7B / 14B / Llama gộp dưới một tiêu đề "New 200", và ghi NoRerank thay Passages-NoRerank.

**Bản 8, dàn lại 28/12** (Tectonic; chữ độn lấy từ văn xuôi thật của bài báo gốc, nhiều đoạn khác nhau; chưa gồm trích dẫn trong dòng):

| Bảng 1 | Số từ | Vừa 4 trang |
|---|---|---|
| Đủ 7 cột số, `\footnotesize`, bóp khoảng cách (cách của bản 6) | 1.875 | 3/4 mẫu |
| 4 cột số, cỡ chữ mặc định | 1.875 | 2/4 |
| **4 cột số, cỡ chữ mặc định (chọn)** | **1.825** | **7/8** |
| như trên | 1.800 | 7/8 |

Bảng 4 cột vừa khít một cột, không tràn lề. Một mẫu có nhiều từ dài vẫn tràn ở mọi mức, nên viết xong mỗi mục phải dàn lại; nếu tràn thì bớt chữ ở mục 3, 4 trước, rồi mới bỏ hàng LayerCut ở Bảng 1, không đụng tới các ý bắt buộc ở mục 9.

---

## 5. Hình và bảng

**Hình 1 (hai cột): pipeline trên một câu thật, `drug_8906`.** Vừa là sơ đồ kiến trúc, vừa là ví dụ vào / ra. Trên: chuỗi hộp thao tác. Dưới mỗi hộp: câu bằng chứng còn hay mất, và câu trả lời. Có một đồ thị nhỏ `c3` nối `c4`.

| Bước | Nội dung thật | Đủ? |
|---|---|---|
| Câu hỏi | Thông thường, thời gian điều trị bằng Comozol đối với các bệnh nấm nhẹ là bao lâu? | |
| Đáp án mẫu | 1 tuần | |
| Passages | "1 tuần đối với các bệnh nấm nhẹ. 2 đến 3 tuần đối với lang ben. 3 đến 4 tuần đối với bệnh nấm da thân" → **1 tuần** | đủ |
| Claims | `c3` tách đúng, đứng đầu danh sách claim → **1 tuần** | đủ |
| Chọn gốc | `c3` (7,80) là láng giềng của `c4` (lang ben; 8,70) nên không làm gốc | |
| FlatSum | mất câu "1 tuần đối với bệnh nấm nhẹ" → **2 đến 3 tuần** | không đủ |
| CLAIMS | mất câu đó, còn viết 3 – 4 tuần "phù hợp với các bệnh nấm da nhẹ đến vừa" → **3 đến 4 tuần** | không đủ |

Chú thích phải ghi: ví dụ được **chọn**, trong 14 câu sạch có cùng kiểu; phần tiếng Việt có bản dịch tiếng Anh. Bộ chấm xếp câu này là "rời rạc" vì "1 tuần" vẫn xuất hiện ở một câu khác không nói về nấm nhẹ.

**Hình 2 (một cột, hai ô): sổ cái bằng chứng.** Mỗi thao tác hai cột cạnh nhau: thay đổi P(đủ) và thay đổi ĐÚNG, tính bằng điểm. Ô (a) 600 câu, ô (b) 120 câu hai bài. Dấu sao ở bước đặt trước có ý nghĩa; gạch chéo ở cột P(đủ) của bước tách claim (người chấm chưa xác nhận). Đọc được khi in đen trắng.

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

**Bảng 1: kết quả chính** (tỉ lệ ĐÚNG; cột cuối ROUGE-L)

| Cấu hình | Test 400 | 200 mới | 200 mới, 14B viết | ROUGE-L test |
|---|---|---|---|---|
| NoContext | 0,313 | – | – | 0,356 |
| NoRerank | 0,790 | – | – | 0,501 |
| Passages | 0,815 | 0,885 | 0,890 | 0,498 |
| **PassagesCut** | 0,803 | 0,860 | 0,875 | 0,511 |
| Claims | 0,723 | 0,780 | 0,835 | 0,451 |
| ClaimsCut | 0,715 | 0,795 | – | 0,453 |
| GraphCut | 0,725 | 0,740 | – | 0,452 |
| LayerCut | 0,700 | 0,760 | – | 0,464 |
| FlatSum | 0,650 | 0,670 | – | 0,404 |
| CLAIMS | 0,620 | 0,605 | 0,725 | 0,390 |
| CLAIMS+Q | 0,578 | 0,705 | – | 0,330 |
| CLAIMS+Top1 | 0,798 | – | – | 0,477 |

**Ba cột chuyển xuống Appendix B**

| Cấu hình | 200 mới, Llama | Hai bài, đủ đoạn (120) | ViHERMES (160) |
|---|---|---|---|
| Passages | 0,865 | 0,708 | 0,700 |
| PassagesCut | 0,875 | 0,700 | 0,663 |
| Claims | – | 0,608 | – |
| ClaimsCut | – | 0,358 | – |
| GraphCut | 0,770 | 0,417 | 0,506 |
| LayerCut | – | 0,408 | – |
| FlatSum | – | 0,325 | – |
| CLAIMS | 0,580 | 0,358 | 0,406 |

Ghi chú dưới bảng: mỗi phép so sinh lại Passages trong cùng lượt chạy, nên trên test có ba số gần nhau: 0,815 (bảng này), 0,810 (gộp 600 câu), 0,818 (6.4). Dấu "–" là không chạy. Cột 14B: 14B viết claim, triple, tóm tắt, 7B trả lời; Passages ở cột này là sinh lại trên cùng ngữ cảnh (lệch 1 câu), PassagesCut khác cột trước vì L tính theo bản tóm tắt của 14B. CLAIMS+Q: hai cột lệch chiều nhau so với CLAIMS; số gộp 600 câu là 0,620, nêu ở 6.1. Cột hai bài (Appendix): hai đoạn vàng được đặt đầu, nên PassagesCut ở đó **không** phải phép thử của reranker. Mention-Hop báo ở 6.4 vì dùng truy xuất thật.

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
| "Đóng góp là kết quả âm?" | Là chẩn đoán có định lượng, kèm quy tắc dùng được và dữ liệu |

---

## 7. Việc cần làm

| Mã | Việc | Bắt buộc |
|---|---|---|
| W1 | Tuấn duyệt bản 8 của dàn ý (bản 7 đã duyệt 27/12) | Có |
| W2 | Vẽ Hình 1, Hình 2 (dữ liệu ở mục 5) | Có |
| W3 | Lấy BibTeX từ nguồn chính thức cho các bài ở mục 8 | Có |
| W4 | Đổi title trong `report/main.tex` theo 1.1 (đang là tên cũ) | Có |
| W5 | Viết báo cáo theo mục 4, kiểm 4 trang sau mỗi mục | Có, hạn nộp 07/01/2027 |
| W6 | Đóng gói code, dữ liệu, notebook lên Drive, mở quyền xem, thử link ở chế độ ẩn danh | Có |
| W8 | Điền họ tên đầy đủ, MSSV, trường vào `report/main.tex` (đang là TODO) | Có |
| W7 | Nhóm xác nhận có dữ liệu đồ án giữa kỳ dùng lại được không (xem mục 9) | Nên |

Thực nghiệm và chấm tay đã xong: `docs/giai_doan_6/README.md`, 5.2 và 5.3; `docs/giai_doan_6(2)/README.md`, 2.4 và 3.6; `docs/giai_doan_6(3)/README.md`, mục 11.

## 8. Tài liệu cần trích dẫn

- **Đề tài và dữ liệu:** Guan et al., ACL 2026 (`2026.acl-long.743`); ViMedAQA, Tran et al., ACL SRW 2024 (`2024.acl-srw.31`); ViHERMES (2602.07361).
- **Tóm tắt, đồ thị:** RAPTOR (2401.18059); GraphRAG (2404.16130); SiReRAG; RAG vs. GraphRAG (2502.11371); Nishida (`2026.tacl-1.29`); NavTree (2610.06902); Gong (2611.25151); Laitenberger (2506.03989).
- **Biến đổi và mất bằng chứng:** Ross (2605.30790); An (2601.00821); KEEP-Bench (2610.26827); Łajewska (2503.19114); Panthi (2606.21807); RECOMP (2310.04408); Joren (2411.06037); Zarrinkia (2603.14045).
- **Y khoa:** Caruzzo (2607.09349); Nourbakhsh (2606.04127).
- **Truy xuất nhiều bước:** IRCoT (2212.10509).
- **Model và công cụ:** Qwen2.5 (2412.15115), trang model bản AWQ 7B và 14B; Llama 3.1 và trang model bản AWQ; bge-m3 (2402.03216); bge-reranker-v2-m3; vLLM (2309.06180); BM25; RRF; UPGMA; ROUGE; BLEU; BERTScore; LLM-as-a-judge (2306.05685); McNemar; Holm; Cohen's kappa; trang model Gemini 3.5 Flash-Lite và Claude Opus 5.5.
- **Nếu còn chỗ:** 2506.05690, 2506.06331 (đánh giá GraphRAG); 2609.37469; F-GraphRAG; MuSiQue (2108.00573).

Không gõ BibTeX từ trí nhớ. References không tính vào 4 trang nên trích đủ.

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
| Ít nhất một baseline | NoContext, Passages-NoRerank, Passages, PassagesCut |
| Độ đo tự động phổ biến | ROUGE-L trong Bảng 1; BLEU-4, BERTScore ở Appendix |
| LLM-as-a-judge, chấm tay: tiêu chí và quy trình | Mục 5: tiêu chí ĐÚNG, định nghĩa đủ, tên model, có người chấm đối chiếu theo cùng tiêu chí, không thấy nhãn máy |
| Phân tích định lượng, ablation | 6.1–6.4, Bảng 1, Hình 2 |
| Phân tích định tính: đúng, sai, ca khó, error analysis | 6.5 và Hình 1 |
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
