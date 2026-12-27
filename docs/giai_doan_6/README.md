# Giai đoạn 6: Thực nghiệm bổ sung trước khi viết báo cáo

**Trạng thái (tối 26/12/2026):** kế hoạch bản 2, Tuấn duyệt 24/12. Code khóa ở `ec0e63fe6e`. **Mọi khối K, F, G, V, M đã chạy, chấm và tính lại độc lập**; kết quả ở 5.2 và 5.3. Phiếu H3 đã chấm, **dưới ngưỡng** (5.3). Phiếu H4 đã chấm: bộ chấm đủ **dưới ngưỡng trên ViHERMES**, nên V2 chỉ là mô tả. Mọi việc chấm tay đã xong. Tiến độ từng việc ở mục 10.
**Hạn:** khóa thực nghiệm trưa 31/12/2026. Viết báo cáo là Giai đoạn 7 (`docs/giai_doan_7/README.md`, 31/12 – 06/01). Hạn nộp mới 07/01/2027.

**Đọc nhanh:** mục 1 (vì sao), mục 3 (chuỗi so sánh), mục 5 (phép so đặt trước), mục 9 (lịch), mục 10 (danh sách việc), mục 12 (đối chiếu yêu cầu giảng viên).

---

## 1. Mục tiêu

Biến kết luận từ *"tóm tắt nhiều tầng làm mất bằng chứng"* thành *"mỗi thao tác làm mất bao nhiêu, đã đối chứng độ dài, lặp lại trên câu mới, dữ liệu khác và model khác"*.

**Không phải mục tiêu:** làm cho CLAIMS thắng, hay làm cho nó thua. Mọi kết quả đều được báo.

### 1.1 Lỗ hổng hiện có và cách bịt

| # | Lỗ hổng | Bằng chứng (đo 24/12 trên output đã có) | Bịt bằng |
|---|---|---|---|
| G1 | Bước A1 → A2 gộp ba thay đổi: chọn cây, rút ngắn, viết lại | 29% claim test không nằm trong cây nào; ngữ cảnh A2, Full dài khoảng 2.150 ký tự, A1 và B2 khoảng 4.500 | Khối K |
| G2 | "Thua chỉ vì ngắn hơn?" mới có câu trả lời bằng độ phủ từ vựng trên val | Bảng ngân sách GĐ4 | Khối K (B2cut; mọi bước sau A1cut đều cùng độ dài) |
| G3 | Test 400 đã dùng nhiều lần | Bốn đợt phân tích GĐ3–GĐ6 | Khối F: 200 câu mới |
| G4 | Multi-hop do nhóm dựng, chưa có người kiểm | `docs/multihop_generation.md` | Khối H1 |
| G5 | Nhiều câu multi-hop hỏi theo **vị trí** trong danh sách, mà tách claim xóa thứ tự | Eval 120, phân loại bằng regex: theo vị trí 0,778 → 0,259 (27 câu); "một mục khác trong danh sách" 0,692 → 0,308 (39); còn lại 0,685 → 0,444 (54, p 0,004) | Khối H1 (người phân loại) và khối V |
| G6 | Không biết multi-hop mất ở bước nào | 54/116 câu có claim đáp án ngoài cây | Khối G |
| G7 | Chỉ một LLM | – | Khối M |
| G8 | Bộ chấm khắt khe hơn với tóm tắt; multi-hop chưa hiệu chỉnh | W3: Full lệch 3/5; W3b: xác nhận 27/40 | Khối H2, H3 |
| G9 | Ngược chiều bài gốc mà chưa giải thích | Bài gốc (Bảng 13): CLAIMS hơn "Claim" 11,13%. Nhóm: A1 hơn Full 10,3 điểm | Mục 7; khối V, M cho thêm dữ kiện |
| G11 | Đồ thị có giúp **chọn** claim không? Chưa có đối chứng nào bỏ đồ thị mà giữ độ dài | Val: chọn không cần đồ thị phủ 0,829, chọn trong cây 0,817; multi-hop dev 0,662 và 0,591 | Khối K (A1cut so với TreeCut) |
| G10 | Gộp thực thể có lỗi ("ung thư tử cung" với "ung thư vú") | Bỏ hẳn gộp mờ: 129/165 câu của L7 vẫn bị loại khỏi gốc | Đã trả lời; đưa vào script (T1) và Appendix |

### 1.2 Tính mới, sau khi tìm lại ngày 24/12

Tìm thấy bốn bài gần mà dàn ý chưa có. **T2 xong 25/12:** đã đọc trọn phần thân của F-GraphRAG, Nishida, NavTree (không đọc hết phụ lục). Bài NeurIPS chưa có bản toàn văn công khai, chỉ đọc được abstract đầy đủ. Tìm thêm được GRACE (2611.27350), mới đọc abstract, phần mở đầu và phần tổng quan.

| Bài | Đã làm | Vì sao chưa trùng |
|---|---|---|
| F-GraphRAG, Findings of EMNLP 2026 (`2026.findings-emnlp.2253`) | Đo tỉ lệ sự kiện còn lại sau trích xuất (Rrep), sau chọn lọc (Rsel), và cả hai (Rend) | Rend = Rrep × Rsel, dừng ở truy xuất, không có bước tóm tắt hay chia tầng. Mọi hệ dùng chung **trần** 4.096 token, không cắt từng câu về cùng độ dài. Đơn vị đo là thuộc tính do người gán, chỉ số liên hệ với độ đúng là tương quan theo nhóm năm phần |
| Nishida et al., TACL 2026, *Dissecting GraphRAG* | **Gần K3 nhất.** Đưa nguyên triple theo mẫu cố định tốt hơn cho GPT-4o-mini tóm tắt ở gần như mọi thiết lập; tóm tắt hay bỏ sót chi tiết (mục 5.4 của họ) | **Đính chính sau khi đọc trọn:** mọi cấu hình của họ lấy 10 chunk, mỗi chunk tối đa 100 token, nên độ dài ngữ cảnh **đã gần như bị chặn bằng nhau**. Khác biệt còn lại: báo cáo của họ là đơn vị **truy xuất** (đổi cách viết thì tập chunk lấy về cũng đổi), so triple theo mẫu chứ không phải câu nguyên văn, đồ thị vàng, câu hỏi thực thể sinh theo mẫu, không báo kiểm định. Nếu K3, K4 đúng thì viết là *"cùng chiều với Nishida et al., nay ở cùng độ dài và trong pipeline nhiều tầng"*, không viết như phát hiện mới |
| **NavTree** (arXiv 2610.06902, 30/09/2026) | **Rất gần về ý.** Dùng cây chỉ để tìm đường rồi trả về đoạn gốc; ở cùng ngân sách token thắng RAPTOR, kể cả bản có tóm tắt bằng LLM | Truy xuất trong một tài liệu dài, không có đồ thị claim, không đo đủ / không đủ bằng chứng. **Kết quả ngược chiều phải nêu:** xét từng nút, bản tóm tắt (trích câu) lại hơn đoạn lá tốt nhất, 55,7% so với 50,4% (115 câu); ở 256 token RAPTOR tóm tắt bằng gpt-4o thắng 7,5 điểm. Lá chỉ thắng khi ngân sách chứa nhiều đoạn, vì tóm tắt chiếm chỗ của bằng chứng khác. Vì bài này, **"cấu trúc để tìm, nguyên văn để đọc" và "so ở cùng độ dài" đều không phải ý mới của nhóm** |
| *When Does Graph Retrieval Become Answer-Supporting Evidence?*, NeurIPS 2026 | Kiểm toán từ ứng viên tới câu trả lời; đủ bằng chứng chưa bảo đảm trả lời đúng | Chỉ có abstract: trọng tâm là truy xuất, xếp hạng và cách sắp ngữ cảnh; không nhắc tới tóm tắt |
| **Ross et al.**, 5/2026 (2605.30790); **An**, 7/2026 (2601.00821) | *Thêm 26/12, sau khi khóa thực nghiệm.* Ross: giữ nguyên truy xuất, so 14 cách biểu diễn, đáp án còn hay mất quyết định độ đúng. An: đoạn nguyên văn hơn thông tin LLM trích trong bộ nhớ hội thoại | Mỗi bài đổi một biểu diễn mỗi lần, không tách một pipeline đồ thị nhiều bước. Chi tiết và cách viết: `docs/giai_doan_7/README.md` mục 2 |
| GRACE (2611.27350, 11–12/2026) | Giữ nguyên câu hỏi, can thiệp vào đồ thị bằng chứng (cắt đường, chèn nhiễu, đổi đáp án); "liên quan không phải là đủ" | Bằng chứng do họ dựng sẵn từ Wikidata, không đo pipeline tự làm mất bằng chứng; không có tóm tắt |

**Câu được phép dùng:** *"Prior work measures loss at extraction and selection, or compares summaries with source text as retrieval units. We decompose one published multi-level claim-graph summarizer into its operations, with retrieval fixed, and check each step with human-calibrated sufficiency labels."* Theo quy tắc của T2, vế "hold context length fixed" đã **bỏ khỏi câu nêu tính mới**: Nishida và NavTree đều đã so ở độ dài gần bằng hoặc bằng nhau. Khống chế độ dài chỉ viết ở phần Method, như một biện pháp kiểm soát.

**Không dùng:** "first", "novel framework", "breakthrough", hay "chưa ai đo mất thông tin theo từng bước".

### 1.3 Điểm sáng tạo và lợi ích

**Điểm sáng tạo:** một "sổ cái bằng chứng" cho đúng cơ chế của đề tài. Mỗi thao tác của tóm tắt nhiều tầng có một đối chứng riêng, nên trả lời được ba câu mà bài gốc và dàn ý hiện tại đều chưa trả lời:
1. Đồ thị có chọn claim tốt hơn một danh sách xếp hạng cùng độ dài không?
2. Viết lại bằng LLM có giữ bằng chứng kém hơn chép nguyên văn cùng độ dài không?
3. Cả pipeline có hơn việc **chỉ cắt ngắn đoạn thô** không?

Câu 3 là câu có ích nhất với người làm RAG: cắt ngắn không tốn lời gọi LLM nào, CLAIMS tốn khoảng 90.

**Hai ý tưởng cải tiến đã thử rẻ và loại** (độ phủ từ vựng, val 100 / multi-hop dev 60):

| Ý tưởng | Kết quả | Quyết định |
|---|---|---|
| Giữ đồ thị để chọn, đưa nguyên văn claim (TreeCut) | 0,817 / 0,591; chọn không cần đồ thị được 0,829 / 0,662 | Không đề xuất làm phương pháp; giữ làm một mắt xích của chuỗi |
| Tóm tắt rồi chép lại các claim điểm cao bị rơi (4 mức tham số) | Tốt nhất 0,866 / 0,711; đoạn thô cắt cùng độ dài 0,911 / 0,955 | Bỏ |

Phương pháp đề xuất ở mục 8 của báo cáo vẫn là **Mention-Hop** (multi-hop eval 0,242 → 0,467), như dàn ý.

**Ai được lợi:** người xây RAG biết thao tác nào nên bỏ; người đánh giá GraphRAG có quy trình tách thao tác dùng lại được; cộng đồng tiếng Việt có tập multi-hop được người kiểm và một phép kiểm trên ViHERMES.

---

## 2. Nguyên tắc

1. Viết phép so, cách đọc và commit hash vào mục 5 **trước** khi chạy test, tập mới hay ViHERMES.
2. Val chỉ để sửa lỗi định dạng. Không chỉnh nội dung prompt theo điểm.
3. Các cấu hình đã khóa (B2, A1, A2, Full, H, Ours) giữ nguyên định nghĩa.
4. Mỗi khối chạy một lần. Chạy lại chỉ khi lỗi kỹ thuật, và phải ghi lý do.
5. Batch theo bước, cache mọi output, chia hai T4, chạy thử trước.
6. Nhãn của người do người chấm, độc lập, không dùng AI.
7. Không bảo đảm được "không vết xước". Mục tiêu là mỗi lỗ hổng hoặc đã bịt, hoặc được nêu trong Limitations.

---

## 3. Khối K: tách từng thao tác (quan trọng nhất)

### 3.1 Chuỗi

```
B2 ─tách claim─> A1 ─cắt─> A1cut ─đồ thị─> TreeCut ─bỏ câu hỏi─> LayerCut ─viết lại─> A2 ─chia tầng─> Full
                           └──────────────── cùng độ dài, khoảng 1.900–2.200 ký tự ────────────────┘
B2 ─cắt─> B2cut   (đối chứng: chỉ cắt ngắn đoạn thô)
```

| Cấu hình | Định nghĩa chính xác | Đổi đúng yếu tố nào |
|---|---|---|
| **A1cut** | Mọi claim xếp theo điểm reranker giảm dần, lấy từ trên xuống tới khi thêm claim kế tiếp sẽ vượt L | Độ dài |
| **TreeCut** | Như A1cut, chỉ lấy claim nằm trong cây của ít nhất một gốc (gốc của Full) | Đồ thị giới hạn tập chọn |
| **LayerCut** | Cùng tập cây; thứ tự: gốc trước, rồi tầng gần gốc tới xa gốc, luân phiên giữa các gốc, trong tầng theo mã claim | Bỏ điểm câu hỏi khi xếp claim (prompt tóm tắt gốc cũng không thấy câu hỏi) |
| **B2cut** | Phần đầu của ngữ cảnh B2, dài L, dừng ở ranh giới từ | Độ dài, không qua claim |

- **L = min(độ dài ngữ cảnh A2, độ dài ngữ cảnh Full)** của chính câu đó, tính cả phần đánh số. Multi-hop dùng L của Fullg.
- Cả bốn cấu hình **không gọi LLM** để dựng ngữ cảnh và luôn giữ ít nhất 1 claim.
- Cấu hình nguyên văn không bao giờ dài hơn A2 hay Full, nên nếu chúng thắng thì không phải do dài hơn.

### 3.2 Điểm phải nói rõ khi diễn giải

- LayerCut → A2 là phép so sạch nhất cho "viết lại": cùng cây, cùng không thấy câu hỏi. A2 còn được lợi vì dài hơn L ở 205/400 câu.
- Các gốc vẫn được chọn có dùng câu hỏi (reranker chấm bản tóm tắt thử của từng claim với câu hỏi), nên LayerCut không hoàn toàn "mù" câu hỏi.
- Thứ tự thao tác là một lựa chọn; đổi thứ tự có thể cho phần đóng góp khác.
- A1cut và TreeCut giống hệt nhau ở 112/400 câu test, nên phần khác biệt chỉ đến từ 288 câu còn lại.

### 3.3 Đã xem trước (khai báo)

Độ phủ đáp án từ vựng, không phải nhãn đủ:

| | B2 | A1 | A1cut | TreeCut | LayerCut | A2 | Full | B2cut |
|---|---|---|---|---|---|---|---|---|
| Val 100 | 0,946 | 0,905 | 0,829 | 0,817 | 0,802 | 0,803 | 0,764 | 0,876 (cắt theo độ dài A2) |
| Multi-hop dev 60 (đủ đoạn hai bài) | 0,980 | 0,930 | 0,662 | 0,591 | 0,622 | chưa có | 0,628 | chưa đo |

**Đọc trước:** phần rơi lớn nhất có vẻ nằm ở **rút ngắn danh sách claim**, không phải ở viết lại; LayerCut và A2 ngang nhau trên val. Độ phủ từ vựng không phân biệt được "có chữ" với "gắn đúng đối tượng", nên vẫn phải chấm đủ / không đủ. Nhưng nhóm phải sẵn sàng sửa câu "bằng chứng mất vì tóm tắt".

**Kiểm khả thi trên test (chỉ độ dài, không xem điểm):** dựng lại ngữ cảnh A1 từ file đồ thị trùng 400/400; gốc của A2 và Full giống nhau 400/400; 0 câu vượt L; trung vị A1cut 1.947, TreeCut 1.889, LayerCut 1.888, B2cut 1.980, L 1.994 ký tự.

**Đính chính khi cài đặt (25/12, chưa có nhãn nào):** script xem trước ngày 24/12 không được lưu. Code chính thức (`src/contexts.py`) viết theo đúng định nghĩa ở 3.1 cho LayerCut hơi khác: trung vị test 1.884 (bảng trên 1.888), độ phủ val 0,800 (0,802), multi-hop dev 0,611 (0,622). A1cut và TreeCut trùng cả hai số độ phủ. Dùng code chính thức; không chỉnh thứ tự claim để khớp số cũ.

### 3.4 Chạy

- **Dữ liệu:** test 400 (ngữ cảnh lấy nguyên từ output đã khóa) và 200 câu mới của khối F.
- **Sinh câu trả lời:** bốn cấu hình mới, cộng B2 và Full sinh lại **cùng lượt**, cache riêng, vì vLLM không tất định theo lô. Số chính thức cũ giữ nguyên; số sinh lại chỉ dùng để so với cấu hình mới.
  - **Đo mức lệch do sinh lại (25/12, test 400):** ngữ cảnh giống 400/400. B2 có 354 câu trả lời giống hệt, 9 câu đổi nhãn (ĐÚNG 0,815 bản chính thức, 0,810 bản sinh lại); Full có 365 câu giống hệt, 3 câu đổi nhãn (0,620 cả hai). Câu trả lời giống nhau thì nhãn judge giống nhau hoàn toàn. Khi viết phải ghi rõ đang dùng bản nào.
  - **Giới hạn:** A1 và A2 trên test 400 là bản cũ, không sinh lại. Vì vậy phép so ĐÚNG giữa LayerCut và A2 (chỉ mô tả) có lẫn mức lệch này trên test 400; trên 200 câu mới thì mọi cấu hình cùng lượt. K1, K2, K3 đo trên ngữ cảnh nên không bị ảnh hưởng.
- **Chấm:** judge-v2 và suff-v2, không đổi.

---

## 4. Các khối khác

### 4.1 Khối F: 200 câu mới

- **Nguồn:** split test của ViMedAQA (2.217 câu), 50 câu mỗi chủ đề, seed 2026, bỏ mọi câu trùng test 400 và val 100.
- **Bài viết:** ưu tiên bài chưa dùng, tối đa 1 câu mỗi bài. Số bài chưa dùng theo mã chủ đề của HF: 18, 307, 166, 336. Nhóm 18 bài (body-part) phải lấy thêm câu khác từ bài đã dùng, context không trùng câu cũ. Đã kiểm 24/12: có 18 + 60 = 78 bài dùng được, đủ cho 50 câu. Ghi rõ trong báo cáo rằng chủ đề này không hoàn toàn mới về bài viết.
- **Đi lại toàn bộ pipeline:** truy xuất, S1–S9, rồi khối K. Kiểm R@5 mức bài; lệch hơn 5 điểm so với test cũ thì tìm lỗi trước khi sinh câu trả lời.
- **Chỉ báo tập đủ.** Không gắn cờ lỗi dữ liệu cho tập này.

- **Cổng truy xuất (25/12, đạt):** R@5 theo bài của 200 câu mới 97,5, test cũ 97,2; Hit@5 theo đoạn 96,5 so với 94,8.

### 4.2 Khối G: multi-hop đủ đoạn hai bài

- A1g, A1cutg, TreeCutg, LayerCutg, A2g, B2gcut trên eval 120; B2g và Fullg đã có. Riêng A2g phải gọi LLM tóm tắt. Claim và đồ thị lấy từ `outputs/graphs/Fullg_multihop.jsonl`.
- Chỉ **mô tả**: tập này đã phân tích nhiều. Báo riêng theo loại câu do người gắn ở H1.

**Giới hạn về độ dài (25/12):** ở khối này L theo Fullg, không theo A2g, vì A2g sinh sau (3.1). Không ngữ cảnh cắt ngắn nào dài hơn Fullg, nhưng B2gcut dài hơn A2g ở 59/120 câu (LayerCutg 43/120). Vì vậy không gọi LayerCutg → A2g là "cùng độ dài" trên multi-hop.

### 4.3 Khối V: ViHERMES

- **Dữ liệu:** Nguyen et al., ACIIDS 2026, repo `ura-hcmut/ViHERMES`; 1.561 câu, 998 đoạn. License của repo là MIT (README ghi cho code); phần dữ liệu không ghi riêng nên chỉ trích dẫn và dẫn link, không phát tán lại.
- **Mẫu:** 80 câu 2 bước + 80 câu 3 bước, seed 42. **Mỗi bộ văn bản (`source_tuple_id`) một câu**, vì mỗi mức chỉ có 104 bộ cho 312 câu.
- **Điều kiện lọc, chốt trước:** đoạn bằng chứng chia ra ước không quá 6 đoạn 1.200 ký tự, đáp án không quá 800 ký tự. Còn khoảng 100 bộ 2 bước và 87 bộ 3 bước. Chạy thử trên 14 bộ không nằm trong mẫu.
- **Ngữ cảnh:** chia đoạn bằng `chunk_section` (1.200/200) như kho chính; mọi đoạn bằng chứng, thêm ít nhất 2 đoạn nhiễu do BM25 chọn từ văn bản khác, tổng tối thiểu 5 đoạn; xếp theo reranker. Không đo truy xuất.
- **Cấu hình:** Raw (tương ứng B2), RawCut (tương ứng B2cut), TreeCut, Full. L tính theo Full, không sinh A2.
- **Prompt trả lời:** bỏ giới hạn "1–3 câu", yêu cầu trả lời đủ từng ý, `max_tokens` 512, giống nhau cho mọi cấu hình. Prompt tách claim **không sửa**, chỉ thay tiêu đề bài bằng tên văn bản.
- **Khai báo:** câu hỏi do LLM sinh; phần lớn mẫu đã đọc là nhiều câu hỏi song song, không phải nối cầu. Nó kiểm việc gom thông tin từ nhiều văn bản.

### 4.4 Khối M: model thứ hai

- **Model:** `hugging-quants/Meta-Llama-3.1-8B-Instruct-AWQ-INT4`. Khác họ Qwen và Gemini, cùng kiểu lượng tử hóa AWQ. Tiếng Việt không nằm trong danh sách ngôn ngữ của model nên phải qua cổng.
- **Cổng, 20 câu val:** (a) ít nhất 19/20 câu trả lời bằng tiếng Việt; (b) ít nhất 95% đoạn tách được claim; (c) triple phải dùng cách dự phòng không quá 10%; (d) B2 đúng ít nhất 12/20.
- **Trượt cổng:** thử `aisingapore/Llama-SEA-LION-v3-8B-IT` (có hỗ trợ tiếng Việt; không có bản AWQ chính thức nên phải chạy fp16 trên cả hai T4). Trượt nữa thì bỏ khối M và ghi vào Limitations.
- **Kết quả cổng (25/12, đạt cả bốn):** (a) 20/20; (b) 100/100 đoạn; (c) 0,4%; (d) 15/20. Dùng Llama, không cần SEA-LION. **Lưu ý khi diễn giải:** Llama tách 21,4 claim mỗi đoạn, 22/100 lời gọi tách claim và 62/100 lời gọi bổ sung bị cắt ở giới hạn token. Giữ nguyên prompt và giới hạn, không chỉnh theo model.
- **Chạy trên 200 câu mới:** model thứ hai làm **mọi** bước LLM. Cấu hình B2, B2cut, TreeCut, Full. L tính theo Full, không sinh A2.
- **Lượt chính (25/12, đã kiểm, chưa có nhãn):** 4 × 200 câu, đủ câu, không rỗng, không vượt L. Hai điều phải nói khi đọc M1, M2:
  - **Tách claim bị cắt nhiều nhưng không thấy phủ kém đi:** 145/986 lượt tách và 494/986 lượt bổ sung chạm giới hạn token (Qwen: 2 và 0). Code chỉ bỏ claim cuối viết dở. Đo bằng độ phủ từ vựng: claim của Llama phủ 0,851 số từ của đoạn (Qwen 0,746); riêng 145 đoạn bị cắt là 0,795 so với 0,697; phủ đáp án 0,967 so với 0,942 (đoạn thô 0,970). Vì vậy không giải thích Full của Llama thua bằng việc bị cắt. Đây là độ phủ từ vựng, không phải nhãn đủ.
  - **Ngữ cảnh Full của Llama dài hơn:** trung vị 3.374 ký tự (B2 4.318). L vì thế lớn hơn ở Qwen, nên B2cut và TreeCut của hai model không so trực tiếp với nhau; chỉ so trong cùng một model.
- **Bẫy:** `run_claims` gộp claim theo `chunk_id`, nên phải dùng `--out-dir` và `--cache` riêng, nếu không claim của hai model sẽ trộn vào nhau.

### 4.5 Khối H: người chấm

| Mã | Việc | Số lượng | Ai |
|---|---|---|---|
| H1 | Kiểm câu multi-hop eval: (1) câu hỏi hiểu được và chỉ ra đúng một thực thể ẩn; (2) đáp án đúng theo hai đoạn; (3) loại chỉ dẫn: vị trí / loại trừ trong danh sách / quan hệ nội dung | Người 1: 120 câu. Người 2: 40 câu ngẫu nhiên để tính kappa | Hai người không dựng tập |
| H2 | Xác nhận câu multi-hop máy nói tóm tắt làm mất bằng chứng | 40 câu mất (trong 75) + 12 câu còn đủ trộn vào | Người chưa xem nhãn |
| H3 | Xác nhận bước viết lại: LayerCut đủ mà A2 không đủ, theo máy; nếu bước này không có ý nghĩa thì chuyển sang bước rơi nhiều nhất | Tối đa 30 câu + 10 câu cả hai đủ trộn vào | Người chưa xem nhãn |
| H4 | Kiểm hai bộ chấm trên ViHERMES | 30 mục: Raw, RawCut, Full mỗi loại 10 | Người chưa xem nhãn |

- H2–H4 dùng lại `scripts/check_sufficiency.py` và hướng dẫn cũ; H1 cần phiếu mới.
- **Tập multi-hop sạch** = câu người 1 cho đạt cả (1) và (2). Báo kết quả trên tập đủ và tập sạch.
- H2, H3: báo tỉ lệ xác nhận kèm KTC Wilson, nhân vào số câu máy đếm như W3b. Cận dưới không vượt 0,5 thì con số của máy chỉ dùng để mô tả.

---

**Kết quả H1, H2 và phiếu gộp thực thể (25/12):**

| Phiếu | Người chấm | Kết quả |
|---|---|---|
| H1 | 2 người (120 và 40 câu) | Câu hỏi đạt 117/120, đáp án đạt 120/120. **Tập multi-hop sạch: 117 câu** (bỏ 3 câu có thực thể ẩn không duy nhất hoặc sai). Hai người: câu hỏi đồng ý 39/40 (kappa 0,655, thấp vì gần như chỉ có một nhãn), đáp án 40/40, loại chỉ dẫn 40/40 (kappa 1,0) |
| H2 | 1 người, 52 mục | Máy nói không đủ: người xác nhận **40/40** [0,912; 1,000], đạt ngưỡng. Máy nói đủ: người xác nhận 8/12 [0,391; 0,862]; cả 4 mục lệch người ghi ROI_RAC. Tức máy không phóng đại phần mất ở multi-hop, có thể còn đếm thiếu |
| Gộp thực thể | 1 người, 40 nút | 21/40 nút gộp từ hai tên trở lên bị gộp sai = 0,525 [0,375; 0,671]; 17 đúng, 2 không rõ. Một người chấm, lấy mẫu trong 3.790 nút gộp mờ, không phải trong mọi nút |

ĐÚNG B2g → Fullg theo loại chỉ dẫn do người gán (mô tả): vị trí 0,647 → 0,265 (34 câu); một mục khác 0,714 → 0,310 (42); nội dung 0,750 → 0,477 (44). Cả ba loại đều giảm, nên phần thua không chỉ đến từ câu hỏi theo vị trí.

**Giờ chấm:** không dùng và không nêu trong báo cáo (Tuấn chốt 25/12), vì giờ ghi trong phiếu H1 không khớp giờ lưu file, còn H1b và H2 bỏ trống.

---

## 5. Đăng ký trước

**Commit khóa code và prompt:** `ec0e63fe6e` (25/12/2026, trước khi chạy test, 200 câu mới và ViHERMES).
Kiểm định McNemar chính xác, hai phía; CI bootstrap ghép cặp 95%; Holm trong từng nhóm.

| Nhóm | Phép so | Tập | Giả thuyết |
|---|---|---|---|
| **K** (4) | K1. P(đủ) A1 → A1cut (rút ngắn) | 600 = test 400 + 200 mới | Giảm |
| | K2. P(đủ) A1cut → TreeCut (đồ thị chọn) | như trên | Không đoán chiều |
| | K3. P(đủ) LayerCut → A2 (viết lại) | như trên | Không đoán chiều |
| | K4. ĐÚNG Full → B2cut (cả pipeline so với chỉ cắt ngắn) | như trên | Tăng |
| **F** (2) | F1. ĐÚNG B2 → Full; F2. P(đủ) B2 → Full | 200 mới | Giảm |
| **V** (2) | V1. ĐÚNG Raw → Full; V2. P(đủ) Raw → Full | ViHERMES 160 | Giảm |
| **M** (2) | M1. ĐÚNG B2 → Full; M2. P(đủ) B2 → Full, model thứ hai | 200 mới | Giảm |

**Khai báo:** trên test 400, nhãn của B2, A1, A2, Full đã biết trước khi đặt nhóm K; nhãn của bốn cấu hình mới thì chưa ai xem. Vì vậy luôn báo riêng ba con số: 400 câu cũ, 200 câu mới, và gộp.

**Phụ, mô tả:** B2 → B2cut; TreeCut → LayerCut; B2cut so với A1cut; tỉ lệ ĐÚNG của mọi bước; mọi số của khối G; mọi phép so theo loại câu.

**Công suất (mô phỏng, alpha 0,0125 là mức chặt nhất của Holm 4):** 600 câu, 10% cặp lệch: hiệu ứng 5 điểm phát hiện được 91%, 3 điểm chỉ 40%. Với 15% cặp lệch thì 5 điểm còn 73%, 20% cặp lệch còn 54%. Với K4 (khoảng 30% cặp lệch): 10 điểm phát hiện 97%, 7,5 điểm 79%. Bước nào không có ý nghĩa thì viết "không phát hiện được", không viết "không mất". Ở alpha 0,05 và 25% cặp lệch, 200 câu phát hiện hiệu ứng 10 điểm với xác suất 78%, 19,5 điểm gần 100%.

### 5.1 Cách đọc, chốt trước

| Kết quả | Câu chuyện của báo cáo |
|---|---|
| K4 tăng | Câu kết chính: ở cùng độ dài, chỉ cắt ngắn đoạn thô đã hơn cả pipeline đồ thị |
| K4 không tăng | Thua phần lớn vì ngắn: phải viết như vậy, kể cả khi trái dàn ý |
| K1 giảm, K3 không có ý nghĩa | Chỗ hỏng là **rút ngắn và chọn claim**, không phải việc LLM viết lại. Sửa mọi câu đang quy lỗi cho tóm tắt |
| K3 giảm | **Viết lại** cũng làm mất bằng chứng, ngay ở cùng độ dài và cùng cây |
| K2 giảm | Đồ thị chọn **kém hơn** danh sách xếp hạng cùng độ dài |
| K2 tăng | Đồ thị có ích khi chọn; ghi rõ và nêu thành hướng phát triển |
| K2, K3 không có ý nghĩa | Báo CI. Không viết "đồ thị vô ích" hay "viết lại không mất gì" |
| F1 không lặp lại | Hạ kết luận chính, báo cả hai tập, tìm nguyên nhân trước khi viết |
| V1 ngang hoặc Full thắng | CLAIMS có ích khi thông tin rải nhiều văn bản; thu hẹp kết luận về câu một bước |
| M1 không lặp lại | Kết luận chỉ đúng với Qwen2.5-7B; ghi ngay trong abstract |

### 5.2 Kết quả khối K và F (25/12, đã tính lại bằng code độc lập)

Bảng đầy đủ: `outputs/phan_tich/analyze_gd6_k600_2512.txt`. B2 và Full trên test 400 là bản sinh lại (3.4).

| Phép so | test 400 | 200 câu mới | Gộp 600 [KTC 95%] | p Holm | Đọc theo 5.1 |
|---|---|---|---|---|---|
| K1, P(đủ), A1 → A1cut | −5,2 | −5,5 | 0,858 → 0,805, **−5,3** [−8,0; −2,7] | 0,0005 | Giảm: rút ngắn làm mất bằng chứng |
| K2, P(đủ), A1cut → TreeCut | −1,8 | −1,0 | 0,805 → 0,790, −1,5 [−3,2; +0,5] | 0,19 | Không có ý nghĩa: báo KTC, không viết "đồ thị vô ích" |
| K3, P(đủ), LayerCut → A2 | −3,5 | −3,0 | 0,757 → 0,723, −3,3 [−7,2; +0,2] | 0,16 | Không có ý nghĩa: không viết "viết lại không mất gì", cũng không quy lỗi cho viết lại |
| K4, ĐÚNG, Full → B2cut | +18,2 | +25,5 | 0,615 → 0,822, **+20,7** [+16,3; +24,7] | < 0,0001 | Tăng: câu kết chính |
| F1, ĐÚNG, B2 → Full | – | 0,885 → 0,605, **−28,0** [−35,5; −20,5] | – | < 0,0001 | Lặp lại trên câu mới |
| F2, P(đủ), B2 → Full | – | 0,960 → 0,670, **−29,0** [−35,5; −22,5] | – | < 0,0001 | Lặp lại trên câu mới |

**P(đủ) theo chuỗi, 600 câu:** B2 0,952 → A1 0,858 → A1cut 0,805 → TreeCut 0,790 → LayerCut 0,757 → A2 0,723 → Full 0,675; B2cut 0,887.

- **Rơi vào dòng "K1 giảm, K3 không có ý nghĩa" của 5.1:** không quy lỗi chính cho việc LLM viết lại. GĐ7 phải sửa mọi câu đang viết như vậy.
- **Mô tả, p chưa hiệu chỉnh:** theo máy, bước rơi nhiều nhất là tách claim (B2 → A1, −9,3 điểm, người chỉ xác nhận 14/30, xem H3 ở 5.3; độ dài hai bên gần bằng nhau, trung vị khoảng 4.450 ký tự). Chia tầng (A2 → Full) −4,8 (p 0,012). Bỏ câu hỏi khi xếp (TreeCut → LayerCut) −3,3 (p 0,019). Đoạn thô hơn claim ở cùng giới hạn độ dài: +8,2 (P(đủ)), +8,0 (ĐÚNG), cả hai p ≤ 0,0001.
- **Độ đúng khi viết lại (LayerCut → A2) giảm 6,3 điểm, p 0,0018**, nhưng chỉ là mô tả: không dùng để thay K3. Hai độ đo lệch nhau ở điểm này, phải báo cả hai.
- **P(đủ) và ĐÚNG đi cùng nhau:** ở mọi cấu hình, trả lời đúng 0,77–0,90 khi đủ và 0,22–0,41 khi không đủ.
- **Bổ sung 26/12, phải báo cùng K1 và K3:**
  - **K1 chỉ thấy ở P(đủ), không thấy ở độ đúng.** A1 → A1cut: P(đủ) −5,3 nhưng ĐÚNG 0,742 → 0,742 (36/36, p 1,0). Không viết "rút ngắn claim làm giảm độ đúng" trên câu một bước.
  - **K3 chưa ngã ngũ.** Trên tập sạch 316 câu (mô tả), LayerCut → A2 giảm 7,6 điểm P(đủ), p 0,002; trên 600 câu là −3,3, p Holm 0,16. Kết luận đặt trước vẫn là "không phát hiện được".
  - **Ba bước sau khi chọn claim, gộp lại, có mất** (mô tả, TreeCut → Full, TreeCut không dài hơn Full): P(đủ) 0,790 → 0,675 = −11,5 (105/36) và ĐÚNG 0,730 → 0,615 = −11,5 (123/54), cả hai p < 0,0001. Gồm bỏ câu hỏi khi xếp, viết lại và chia tầng; không quy được cho riêng bước nào.
- **H3:** K3 không có ý nghĩa nên chuyển sang bước rơi nhiều nhất, theo quy tắc ở 4.5. Chọn B2 → A1. Phiếu `suff_h3.xlsx`; kết quả ở 5.3.

### 5.3 Kết quả khối V, M và G (26/12, đã tính lại bằng code độc lập)

Bảng đầy đủ: `outputs/phan_tich/analyze_gd6_2612.txt`.

| Phép so đặt trước | Tập | Trước → sau [KTC 95%] | Mất / được | p Holm | Đọc theo 5.1 |
|---|---|---|---|---|---|
| V1, ĐÚNG, Raw → Full | ViHERMES 160 | 0,700 → 0,406, **−29,4** [−38,1; −20,0] | 60 / 13 | < 0,0001 | Giảm: không thu hẹp kết luận về câu một bước |
| V2, P(đủ), Raw → Full | như trên | 0,900 → 0,569, **−33,1** [−40,6; −25,6] | 56 / 3 | < 0,0001 | Giảm, nhưng **hạ xuống mô tả** vì H4 dưới ngưỡng |
| M1, ĐÚNG, B2 → Full | 200 mới, Llama 3.1 8B | 0,865 → 0,580, **−28,5** [−36,0; −21,0] | 67 / 10 | < 0,0001 | Lặp lại với model thứ hai |
| M2, P(đủ), B2 → Full | như trên | 0,960 → 0,670, **−29,0** [−35,5; −22,5] | 60 / 2 | < 0,0001 | Lặp lại |

**Bốn cấu hình trên hai khối (mô tả):**

| | P(đủ): B2 / B2cut / TreeCut / Full | ĐÚNG: B2 / B2cut / TreeCut / Full | ĐÚNG, Full → B2cut |
|---|---|---|---|
| F, Qwen, 200 mới | 0,960 / 0,905 / 0,815 / 0,670 | 0,885 / 0,860 / 0,740 / 0,605 | +25,5 |
| M, Llama, 200 mới | 0,960 / 0,930 / 0,845 / 0,670 | 0,865 / 0,875 / 0,770 / 0,580 | +29,5 |
| V, ViHERMES 160 | 0,900 / 0,831 / 0,556 / 0,569 | 0,700 / 0,663 / 0,506 / 0,406 | +25,6 |

- **M2 trùng số với F2 là ngẫu nhiên, đã kiểm:** ngữ cảnh Full của hai model khác nhau ở cả 200 câu, nhãn lệch nhau ở 72 câu (36 mỗi chiều). Nhãn B2 giống nhau vì cùng một ngữ cảnh.
- **ViHERMES theo số bước:** ĐÚNG giảm 35,0 điểm ở câu 2 bước và 23,8 ở câu 3 bước (80 câu mỗi loại, mô tả).
- **Chỗ mất khác nhau giữa các tập (mô tả):** TreeCut → Full mất P(đủ) 14,5 điểm (Qwen) và 17,5 điểm (Llama) trên câu mới, nhưng không mất trên ViHERMES (+1,3; p 0,87), nơi phần mất đã xảy ra trước TreeCut. ĐÚNG vẫn giảm 10,0 điểm ở đó (p 0,029).

**Khối G, multi-hop eval 120, đủ đoạn hai bài (chỉ mô tả, p chưa hiệu chỉnh):**

| | B2g | A1g | A1cutg | TreeCutg | LayerCutg | A2g | Fullg | B2gcut |
|---|---|---|---|---|---|---|---|---|
| P(đủ) | 0,967 | 0,892 | 0,492 | 0,392 | 0,317 | 0,283 | 0,342 | 0,800 |
| ĐÚNG | 0,708 | 0,608 | 0,358 | 0,417 | 0,408 | 0,325 | 0,358 | 0,700 |

- **Rút ngắn danh sách claim là chỗ mất lớn nhất:** P(đủ) −40,0 (53/5) và ĐÚNG −25,0. Khác câu một bước, ở đây cả hai độ đo cùng giảm. Viết lại −3,3 (p 0,48).
- Tập sạch 117 câu và cả ba loại chỉ dẫn (H1) cho cùng chiều ở B2g → Fullg và ở bước rút ngắn.

**Soát nhãn (26/12).** Bộ chấm đủ có lúc gán nhầm ý giữa các câu cùng lô. Dò bằng độ trùng từ giữa ý chính với câu hỏi và đáp án trên mọi nhãn GĐ6: K, F, G có 7/4.160 mục nghi ngờ (gồm nhãn B2g, Fullg cũ), V 0/640, M 2/800. Bỏ các câu test và câu mới nghi ngờ cùng 5 câu đã biết từ 21/12 (còn 590): K1 −5,6 (p 0,0001), K2 −1,4 (p 0,24), K3 −3,4 (p 0,08), F2 −28,9; kết luận không đổi. Không chấm lại, giữ số gốc.

**Kết quả H3 (26/12, 1 người, 40 mục, bước tách claim B2 → A1): KHÔNG ĐẠT ngưỡng.** Máy nói mất: người xác nhận **14/30** = 0,467 [0,302; 0,639], cận dưới không vượt 0,5. Máy nói đủ: người xác nhận 10/10.
- **Áp dụng quy tắc ở 4.5:** mức mất P(đủ) ở bước tách claim (−9,3) chỉ để mô tả, luôn kèm số hiệu chỉnh: 62 câu máy đếm × 0,467 = khoảng 29 câu [19; 40], tức 5% [3%; 7%] của 571 ngữ cảnh đủ, thay cho 11% của máy.
- **Không vững ở sát ngưỡng:** 14/30 câu người ghi "sát ranh" (10 nghiêng `DU`, 4 nghiêng `KHONG_DU`). Đổi hết về một phía thì tỉ lệ xác nhận là 10/30 tới 24/30.
- **Hệ quả rộng hơn:** bộ chấm khắt khe với ngữ cảnh dạng claim, nên P(đủ) của A1 có thể bị đánh giá thấp. So sánh giữa đoạn thô và claim (B2 → A1, A1cut → B2cut) chịu ảnh hưởng trực tiếp. K1, K2 so claim với claim, nên độ lệch có thể có ở cả hai bên, nhưng chưa được người kiểm riêng.
- **Không bị ảnh hưởng:** mọi kết quả ĐÚNG, gồm K4, F1, V1, M1, và mức giảm ĐÚNG ở bước tách claim (−9,3; 94/38).

**Kết quả H4 (26/12, 1 người, 30 mục ViHERMES; B2, B2cut, Full mỗi loại 5 đủ và 5 không đủ theo máy):**

| Bộ chấm | Đồng ý | Kappa [KTC 95%] | Kết luận |
|---|---|---|---|
| Đủ / không đủ | 23/30 = 0,767 | **0,533** [0,20; 0,80] | **Dưới ngưỡng 0,6** |
| B2 / B2cut / Full (mô tả, 10 mục mỗi loại) | 0,6 / 0,9 / 0,8 | 0,2 / 0,8 / 0,6 | – |
| Judge, ĐÚNG hay không | 24/30 = 0,800 | 0,600 [0,30; 0,87] | Không đặt ngưỡng trước |
| Judge, ba nhãn | 20/30 = 0,667 | 0,490 | như trên |

- **Chấm lại (26/12, làm sau khi đã biết kết quả lượt 1, nên không thay số chính):** H3 xác nhận 15/30 [0,332; 0,668]; H4 kappa 0,467, judge ĐÚNG hay không 0,537. **Cả hai vẫn dưới ngưỡng, kết luận không đổi.** Hai lượt trùng nhau 39/40 mục ở H3 và 29/30 ở H4 (cột `du`). Số chính là lượt 1; báo cáo nêu cả hai lượt.
- **Hệ quả:** 4.5 không ghi trước cách xử lý khi H4 trượt, nên áp dụng quy tắc của GĐ5 (kappa dưới 0,6 thì chỉ báo mô tả). **V2 và mọi số P(đủ) trên ViHERMES chỉ là mô tả**, không dùng p để kết luận. Không sửa prompt, không chấm lại.
- **V1 giữ là phép so đặt trước**, vì dùng judge chứ không dùng bộ chấm đủ; phải báo kèm kappa 0,600 của judge trên tập này (câu một bước là 0,83).
- **Chiều lệch không có lợi cho kết luận của nhóm (mẫu rất nhỏ):** ở B2, 3/5 mục máy nói không đủ được người sửa thành đủ; ở Full, 2/5 mục máy nói đủ bị người sửa thành không đủ. Nếu theo người thì khoảng cách B2 − Full còn rộng hơn, nhưng mỗi ô chỉ 5 mục nên không dùng làm số báo cáo.
- **Judge không thiên về cấu hình nào thấy được:** số câu ĐÚNG theo người và theo máy là 7 và 6 (B2), 3 và 3 (B2cut), 5 và 4 (Full).

---

## 6. Chi phí

| Khối | GPU (2 × T4) | Judge | Bộ chấm đủ |
|---|---|---|---|
| K (400 câu cũ) | khoảng 50 phút | 240 | 536 |
| F (gồm K trên 200 câu mới) | khoảng 1,6 giờ | 160 | 536 |
| G | khoảng 20 phút | 72 | 240 |
| V | khoảng 1,1 giờ | 64 | 216 |
| M | khoảng 1,6 giờ | 80 | 268 |
| Chạy thử | khoảng 30 phút | khoảng 60, gộp cả hai loại | |
| **Tổng** | **khoảng 6 giờ** | | **khoảng 2.470 lượt gọi** |

- GPU suy từ log `report_test_k5.json` của lượt test 400; model Llama có thể chậm hơn.
- Gemini: lô 10 cho judge, lô 3 cho bộ chấm. Với 450 lượt mỗi ngày, một key mất khoảng 5,5 ngày (**không kịp** nếu bắt đầu 26/12), hai key như ở GĐ5 mất khoảng 2,8 ngày. Vậy cần cả hai key; nếu chỉ có một thì bỏ khối M và V. **Đây là đường găng**, không phải GPU.
- **Thực tế 26/12:** chấm nốt G, V, M hết khoảng 1.000 lượt gọi vì Gemini hay báo quá tải (503), xong trong 75 phút với ba key chạy song song.
- **Cập nhật 25/12:** có thêm key thứ ba, nên không phải bỏ khối nào. Còn lại khoảng 870 lượt nếu không phải gọi lại: G 240 (đủ/không đủ), V 64 + 216, M 80 + 268.

---

## 7. Phân tích không tốn GPU

Gom vào `scripts/analyze_robustness.py`, để không số nào trong báo cáo chỉ nằm ở script tạm:

1. Kết quả multi-hop theo loại câu: regex trước, thay bằng nhãn H1 khi có.
2. Tỉ lệ claim nằm trong cây; số câu có claim đáp án ngoài cây.
3. Độ bền của L7 khi bỏ gộp thực thể mờ (129/165); 40 nút gộp ngẫu nhiên để người đếm tỉ lệ gộp sai.
4. Đối chiếu Bảng 13 của bài gốc. Các khác biệt có thể giải thích, **chỉ nêu là khả năng**: trắc nghiệm so với câu hỏi mở; bốn kho tài liệu so với một; Mistral-7B so với Qwen2.5-7B.

---

## 8. Rủi ro

| Rủi ro | Xử lý |
|---|---|
| Hết lượt Gemini | Chấm theo thứ tự K, F, G, V, M. Cache cho phép chạy tiếp hôm sau |
| Kaggle hết quota hoặc lỗi | Đã kiểm 24/12: còn 30/30 giờ GPU, tuần mới bắt đầu 26/12, dư so với 6 giờ cần. Dự phòng bằng tài khoản khác trong nhóm hoặc Colab |
| Trễ lịch | Cắt theo thứ tự: M → V → G. **Không cắt K, F, H1, H2** |
| Kết quả trái dàn ý | Đã có bảng 5.1; sửa dàn ý GĐ7 trước khi viết |
| Báo cáo quá 4 trang | K vào Hình 2; F, M, V mỗi khối một dòng trong Bảng 1; chi tiết xuống Appendix |
| Người chấm trễ | H1 không cần GPU nên bắt đầu ngay 25/12 |

---

## 9. Lịch

| Ngày | Máy | Người |
|---|---|---|
| 24/12 | Duyệt kế hoạch; T0, T1 | Tuấn chốt ai chấm H1–H4 |
| 25/12 | T3: code khối K, chạy thử val 20; T4: lấy mẫu 200 câu | Bắt đầu H1 |
| 26/12 | Ghi commit khóa vào mục 5. Chạy K, G; truy xuất tập mới. Bắt đầu chấm | H1 |
| 27/12 | Chạy F; cổng model thứ hai | H1 xong; H2 |
| 28/12 | Chạy V, M | H2 xong; H3 |
| 29/12 | Chấm hết phần còn lại | H3, H4 |
| 30/12 | T8: phân tích, tính lại số chính bằng code độc lập | H4 xong |
| 25/12 (thực tế) | T1–T5, khóa code, notebook 09, 10, 11, 12 xong; chấm xong K, F và đúng/sai của G. **Nhanh hơn lịch khoảng ba ngày** | H1, H2, phiếu nút gộp xong; H3 đã có phiếu |
| 31/12 | Trưa: **khóa**. Sửa dàn ý GĐ7 theo bảng 5.1; đưa output lên Drive | Tuấn duyệt dàn ý mới |

Giai đoạn 7: viết 31/12 – 03/01, soát số và trích dẫn 04 – 05/01, đóng gói và nộp 06/01; 07/01 để dự phòng.

---

## 10. Danh sách việc

| Mã | Việc | File | Xong khi |
|---|---|---|---|
| T0 | Quota Kaggle (xong 24/12: còn 30 giờ); nhánh `gd6-thuc-nghiem` | – | Có nhánh |
| T1 | Phân tích mục 7 | `scripts/analyze_robustness.py`, test | In lại đúng 0,714; 54/116; 129/165; bảng G5 |
| T2 | Đọc trọn bốn bài ở 1.2, sửa bảng tính mới | `docs/giai_doan_7/README.md` mục 2 | Trả lời được: có bài nào đã giữ cùng độ dài khi so tóm tắt với nguyên văn trên đồ thị không. Có thì bỏ câu tuyên bố ở 1.2 |
| T3 | Dựng ngữ cảnh A1cut, TreeCut, LayerCut, B2cut từ file đồ thị rồi sinh câu trả lời, kèm B2 và Full cùng lượt | `scripts/run_contexts.py`, test | Xem 3 phép kiểm bên dưới |
| T4 | Lấy 200 câu mới; thêm split `fresh`, `vihermes` cho truy xuất, baseline, `run_claims`; thêm `--model` cho baseline và `run_claims` | `scripts/prepare_fresh.py`, `scripts/run_*.py`, test | 0 câu trùng test/val; 50 câu mỗi chủ đề |
| T5 | Chuẩn bị ViHERMES | `scripts/prepare_vihermes.py`, test | 160 câu, 160 bộ khác nhau, không câu nào thiếu đoạn bằng chứng |
| T6 | Notebook 09 (K, G), 10 (F, M), 11 (V), chia hai GPU | `scripts/make_notebook_contexts.py` | Chạy thử 20 câu không lỗi trên cả hai GPU |
| T7 | Thêm bộ mới vào `run_sufficiency --set`; phiếu H1–H4 | `scripts/run_sufficiency.py`, `scripts/check_sufficiency.py` | Phiếu không lộ nhãn máy và tên cấu hình |
| T7b | Độ đo tự động (ROUGE-L, BLEU-4, BERTScore) cho cấu hình mới và tập `fresh`, `vihermes` | `scripts/run_metrics.py` (regex tên tập), notebook 08 | `metrics.csv` có đủ dòng mới |
| T8 | Phép so mục 5 | `scripts/analyze_gd6.py`, test | Số khớp bản tính độc lập |
| T9 | Ghi kết quả, vị trí output, Drive | file này, `docs/vi_tri_output.md` | Mọi file có dòng vị trí |

**Tiến độ (tối 26/12):**

| Mã | Tình trạng |
|---|---|
| T0–T5 | Xong. T2: vế "giữ cùng độ dài" đã bỏ khỏi câu nêu tính mới |
| T6 | Notebook 09 (K, G), 10 (F), 11 (V) xong và đã kiểm. Khối M tách ra notebook 12, xong và đã kiểm |
| T7 | Bộ chấm và phiếu xong cho H1, H2, H3. H1–H4 đã chấm xong |
| T7b | ROUGE-L, BLEU-4 và BERTScore xong cho K, F, G, V, M; `metrics.csv` đủ 81 dòng |
| T8 | Đủ 10 phép so đặt trước (K, F, V, M), khớp bản độc lập |
| T9 | Kết quả ở 5.2, 5.3; sổ vị trí cập nhật tới tối 26/12; Drive đã có 6 gói (trừ ViHERMES) |

**Ba phép kiểm bắt buộc của T3:** (1) A1 dựng từ file đồ thị trùng ngữ cảnh A1 đã lưu ở mọi câu test; (2) bốn cấu hình mới không dài hơn L ở câu nào; (3) mọi claim của TreeCut và LayerCut nằm trong cây.

**Không làm:** phương pháp mới; Full-qf; tóm tắt có câu hỏi trong prompt (KEEP-Bench đã cho thấy riêng nó chưa đủ); chép lại claim bị rơi (mục 1.3); sửa Mention-Hop; đổi judge hay bộ chấm; đổi ngưỡng gộp rồi chạy lại; tái hiện trên PubMedQA.

---

## 11. Nhật ký rà soát kế hoạch (24/12)

| Lượt | Kiểm gì | Đã sửa |
|---|---|---|
| 1 | Mỗi so sánh có đổi đúng một yếu tố không | Thêm TreeCut (độ dài) và A2q (biết câu hỏi); bản đầu chỉ có "A1-cây" |
| 2 | Cỡ mẫu | Hiệu ứng từng bước nhỏ, 400 câu không đủ: gộp thành 600 |
| 3 | Test đã dùng nhiều lần | Thêm 200 câu mới; model thứ hai chạy trên chính tập này thay vì test cũ |
| 4 | ViHERMES | 312 câu mỗi mức chỉ từ 104 bộ văn bản: lấy một câu mỗi bộ, giảm còn 160 câu |
| 5 | Tính mới | Thêm ba bài gần nhất; thu hẹp câu tuyên bố |
| 6 | Bẫy kỹ thuật | Claim hai model trộn nhau; vLLM không tất định; đoạn ViHERMES dài làm cụt bước tách claim |
| 7 | Dựng được ngữ cảnh không | Chạy thử trên 400 câu: khớp 400/400; ghi 75 câu TreeCut = Tree |
| 8 | Đọc mục 5.4 của Nishida et al. | K3 trùng một phần với phát hiện của họ: đổi cách viết và phải trích dẫn |
| 9 | Chi phí | Gemini mới là đường găng; bỏ các lượt chấm không phục vụ phép so nào |
| 10 | Đối chứng cho chính TreeCut | Chọn không cần đồ thị không thua: rút lại ý định đề xuất TreeCut, thêm A1cut |
| 11 | "Chọn cây" ở bản 1 vẫn lẫn với độ dài (4.483 → 2.981 ký tự) | Cắt trước, chọn sau: từ A1cut trở đi mọi bước cùng độ dài |
| 12 | "Viết lại" ở bản 1 lẫn với việc không thấy câu hỏi | Thêm LayerCut, bỏ A2q (tốn lời gọi, không khống chế được độ dài) |
| 13 | Phép so có ích nhất với người đọc | K4 đổi thành Full so với B2cut |
| 14 | Tính mới, lượt hai | Thêm NavTree; bỏ hai ý khỏi phần được nhận là mới |
| 15 | Yêu cầu giảng viên | Thêm mục 12; ROUGE-L phải vào bảng chính |
| 16 | Đối chiếu câu chữ với code | Sửa mô tả sai về cách chọn gốc ở 3.2 |

---

## 12. Đối chiếu yêu cầu giảng viên (`docs/LM-code_requirements.md`)

| Yêu cầu | Đáp ứng bằng | Còn thiếu |
|---|---|---|
| Mô tả bài toán: phát biểu, phạm vi, vào / ra, ví dụ, hình | GĐ7 mục 2 và Hình 1 | Vẽ hình |
| Dữ liệu: nguồn, quy mô, cách chia, tiền xử lý, chất lượng | GĐ7 mục 5; 200 câu mới, ViHERMES | Nêu rõ nhóm không huấn luyện nên không dùng tập train |
| Điểm cộng: dữ liệu tiếng Việt, tự xây dữ liệu | ViMedAQA, 180 câu multi-hop (người kiểm 120 câu eval, 117 đạt), ViHERMES | – |
| Phương pháp, ít nhất một baseline, khác gì bài gốc | B0, B1, B2, B2cut; mục 4 của báo cáo | – |
| Độ đo **tự động phổ biến** | ROUGE-L, BLEU-4, BERTScore cho mọi cấu hình (81 dòng); ROUGE-L đã vào Bảng 1 của dàn ý | – |
| LLM-as-a-judge: tiêu chí và quy trình | `docs/judge.md`, có kappa với người | Tóm tắt tiêu chí trong thân bài |
| Phân tích định lượng, ablation | Bảng 1, 2; chuỗi khối K | – |
| Phân tích định tính, ca khó, hạn chế | GĐ7 mục 6.5, 7 | Thêm ví dụ từ khối K |
| Hướng phát triển bám kết quả | GĐ7, phần 7 của dàn ý (đã sửa theo 5.1) | – |
| Mục 8: tóm tắt phương pháp đề xuất (nếu có) | Mention-Hop | – |
| Mục 9: code, dữ liệu, notebook trên Drive | T9; gói nộp ở GĐ7 | Thử giải nén và chạy lại từ gói |
| Tiếng Anh, ACL short, 4 trang, PDF, đúng template | GĐ7 | Viết |
| Trích dẫn đủ dataset, model, code | GĐ7 mục 8 (đã thêm ViHERMES, Llama 3.1, NavTree, F-GraphRAG, Nishida) | Lấy BibTeX |

**Đúng đề tài:** "Local Knowledge Graphs" là đồ thị claim theo từng câu hỏi; "Multi-Level Information Summarization" là chuỗi A2 → Full; "Question Answering" là đầu ra. Khối K đo thẳng vào hai cụm đầu.
