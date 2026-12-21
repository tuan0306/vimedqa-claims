# Giai đoạn 5: Tóm tắt có mất mát và ngữ cảnh "trông đủ mà không đủ"

**Trạng thái:** ĐÃ DUYỆT 21/12/2026 (Tuấn yêu cầu thực hiện). Đã chạy xong, kết quả ở mục 12; quá trình ở mục 11. Các số ở mục 1–10 là số đã có từ GĐ1–GĐ4.

**Một dòng:** mở rộng khung *sufficient context* (Joren et al., ICLR 2025) sang ngữ cảnh **đã qua tóm tắt** của CLAIMS: đo tóm tắt biến ngữ cảnh đủ thành không đủ bao nhiêu, thiếu theo kiểu nào (mất / rời rạc / sai lệch), và khi không đủ thì bản tóm tắt có kéo câu trả lời xuống **dưới mức không có ngữ cảnh** (B0) không. Không thêm phương pháp, không dựng dữ liệu mới, không cần GPU.

---

## 1. Vì sao làm, và điều gì đã biết

### 1.1 Từ GĐ1–GĐ4 (đã có)
- CLAIMS (Full) thua B2 19,5 điểm trên test 400. Độ phủ đáp án 0,95 → 0,76; tóm tắt rơi chi tiết theo tầng (99% → 20%).
- Khi có đủ đoạn của cả hai bài, Fullg vẫn thua B2g 35 điểm (GĐ4 Q13).
- Khi đoạn đúng không đứng đầu, Full vẫn thua (GĐ4 R8).
- Ví dụ định tính (`docs/giai_doan_3/vi_du.md`) cho thấy hai kiểu mất mà độ phủ từ vựng không phân biệt được:
  - drug_3751: bản tóm tắt còn "shea butter" nhưng mất câu chống chỉ định; LLM trả lời ngược đáp án.
  - mhf_017: tóm tắt còn "Suy thận cấp" và các biến chứng, nhưng mất liên kết với Albendazol; LLM khẳng định "Albendazol không có tác dụng phụ ở hệ thận".

### 1.2 Tài liệu liên quan (đã đọc abstract và tóm tắt; kiểm chi tiết trước khi trích dẫn)
| Công trình | Đã biết | Chưa làm (khoảng trống) |
|---|---|---|
| Sufficient Context (Joren et al., ICLR 2025, arXiv:2411.06037) | Tách lỗi RAG thành "ngữ cảnh không đủ" và "đủ mà model dùng sai", bằng LLM autorater (93% chính xác); khi không đủ, model thường trả lời sai thay vì từ chối | Chỉ xét ngữ cảnh truy xuất thô, **không xét ngữ cảnh đã tóm tắt**; nhãn chỉ có đủ / không đủ |
| RECOMP (Xu et al., ICLR 2024) | Nén ngữ cảnh; sinh **tóm tắt rỗng** khi tài liệu không giúp, để rơi về không truy xuất | Không kiểm trường hợp bản tóm tắt **gây hại** so với không truy xuất. CLAIMS không có cơ chế tóm tắt rỗng |
| Nhiễu ngữ cảnh (Yoran et al., ICLR 2024; nghiên cứu RAG y sinh 2026, arXiv:2606.04127) | Đoạn thô không liên quan có thể kéo độ chính xác xuống dưới mức không truy xuất | Đo với **đoạn thô nhiễu**, không với bản tóm tắt trơn tru từ chính đoạn liên quan |
| Information preservation in prompt compression (arXiv:2503.19114); BRIEF-Pro (Findings ACL 2026) | Nén làm giảm độ bám nguồn; tóm tắt viết lại dễ rơi chi tiết hơn trích câu gốc | Đo bằng từ / thực thể còn giữ, **không đo mất liên kết** giữa thực thể |
| When to use Graphs in RAG (Xiang et al., ICLR 2026); RAG vs. GraphRAG (Han et al., 2025) | GraphRAG thường thua RAG thường trên câu tra cứu đơn giản | Không tách nguồn lỗi theo từng bước nén |

Phần "chưa làm" là theo những gì nhóm tìm được ngày 18/12 (tìm trên web, đọc abstract), không phải khảo sát đầy đủ.

**Định vị:** "Full thua B2 trên câu một bước" khớp tài liệu, không phải đóng góp mới. Phần mới của GĐ5 là (a) đo *sufficiency* trên ngữ cảnh đã tóm tắt, (b) phân loại kiểu thiếu do tóm tắt, (c) kiểm bản tóm tắt không đủ có gây hại hơn không có ngữ cảnh.

## 2. Câu hỏi và giả thuyết (đặt trước khi chạy)

**Câu hỏi:** Khi CLAIMS tóm tắt ngữ cảnh, thông tin mất theo kiểu nào, và ngữ cảnh tóm tắt không đủ ảnh hưởng tới câu trả lời ra sao so với không có ngữ cảnh?

| Mã | Giả thuyết | Bác bỏ khi |
|---|---|---|
| **H1** | Tóm tắt làm giảm tỉ lệ ngữ cảnh **đủ**: P(đủ \| Full) < P(đủ \| B2) trên test 400; P(đủ \| Fullg) < P(đủ \| B2g) trên multi-hop eval 120 | Chênh lệch ≥ 0 hoặc không có ý nghĩa sau Holm |
| **H2** (phát hiện chính nếu đúng) | Trên các câu test mà ngữ cảnh Full **không đủ**, Full trả lời ĐÚNG **ít hơn B0** (không ngữ cảnh) trên cùng các câu đó: bản tóm tắt không đủ gây hại, không chỉ vô ích | Full ≥ B0 hoặc không có ý nghĩa sau Holm |
| H3 (mô tả) | Trên các câu cả hai ngữ cảnh đều **đủ**, Full ĐÚNG gần bằng B2: lỗi chính không ở bước suy luận | Báo CI; không kiểm định |
| H4 (mô tả) | Trong ngữ cảnh Full không đủ, tỉ lệ kiểu **rời rạc** và **sai lệch** cao hơn trong ngữ cảnh B2 không đủ (B2 chủ yếu là **thiếu**) | Báo tỉ lệ và CI |

**Đối chứng cho H2 (mô tả):** B2 so với B0 trên các câu ngữ cảnh B2 không đủ. Nếu đoạn thô không đủ cũng kéo B2 dưới B0 ngang mức Full, thì tác hại không đặc thù cho tóm tắt, và báo cáo phải nói như vậy.

**Số đã thấy trước, phải khai trong báo cáo:**
- Test: Full ở nhóm độ phủ < 0,5 đúng 0,27 (44 câu) (`analyze_loss.py` bảng 3, GĐ3), B0 toàn tập 0,312. Đây là gợi ý ban đầu cho H2, nên H2 không hoàn toàn độc lập với dữ liệu đã nhìn. Phép so có cặp với B0 trên tập "không đủ" chưa tính.
- Multi-hop 180: Full 0,19 > B0 0,13 (GĐ3 1.1), dù ngữ cảnh Full thiếu bài ẩn theo cách dựng tập. Đây là bằng chứng **ngược** H2 trên multi-hop, nên H2 chỉ đặt cho câu một bước; multi-hop chỉ báo mô tả.

## 3. Thiết kế

### 3.1 Dữ liệu và cặp so sánh (chỉ dùng output đã có)

| Tập | Vai trò | Ngữ cảnh được chấm "đủ / không đủ" | Nhãn trả lời dùng |
|---|---|---|---|
| val 100 | **Phát triển**: sửa prompt, sửa định dạng, chấm tay kiểm bộ chấm | B2, Full | B0, B2, Full |
| multi-hop dev 60 | Phát triển | B2g, Fullg | B0, B2g, Fullg |
| test 400 | **Xác nhận**, chạy một lần | B2, Full | B0, B2, Full |
| multi-hop eval 120 | Xác nhận, chạy một lần | B2g, Fullg | B0, B2g, Fullg |

- Mọi cặp so cùng câu hỏi (có cặp). B2/Full, B2g/Fullg dùng đúng 5 đoạn như nhau: kiểm lại 18/12 khi viết kế hoạch, val 100/100, test 400/400, multi-hop 180/180.
- Dùng B2 gốc (không dùng B2-gd3) để khớp phép so đã khóa B2 → Full. B2, B0 và Full test sinh ở các lượt vLLM khác nhau (Full: Kaggle `vimedqa-04-claims` v13); B2g, Fullg, B0 multi-hop cùng lượt `vimedqa-05-multihop` v2. Câu trả lời đã khóa, GĐ5 chỉ chấm thêm ngữ cảnh.
- Ngữ cảnh lấy nguyên văn trường `context` trong `outputs/<cấu hình>_<split>.jsonl`, tức đúng văn bản LLM đã thấy.
- Không dùng B2/Full trên multi-hop: thiếu bài ẩn theo cách dựng tập, nên không cần chấm.

### 3.2 Bộ chấm ngữ cảnh (sufficiency rater)

- **Model:** Gemini 3.5 Flash-Lite, như judge (`docs/judge.md`). Khác họ với Qwen.
- **Đầu vào mỗi mục:** câu hỏi, đáp án mẫu, ngữ cảnh (multi-hop thêm thực thể ẩn). **Không** có câu trả lời của model, **không** có tên cấu hình. Vì vậy nhãn đủ / không đủ độc lập với nhãn ĐÚNG / SAI của judge.
- **Đầu ra mỗi mục** (`ly_do` trước nhãn, như judge):
  - `du`: `DU` | `KHONG_DU`. Theo nguyên tắc của judge: đáp án mẫu là chuẩn; câu hỏi danh sách: đủ nếu ngữ cảnh chứa ít nhất n/2 mục; chấp nhận diễn đạt khác.
  - `loai` (chỉ khi `KHONG_DU`):
    - `THIEU`: thông tin cần thiết không có trong ngữ cảnh;
    - `ROI_RAC`: thông tin có, nhưng không được gắn với đối tượng của câu hỏi (phải đoán mới nối được). Ví dụ mhf_017;
    - `SAI_LECH`: ngữ cảnh có câu mâu thuẫn với đáp án mẫu về đúng điều được hỏi.
- **Ví dụ trong prompt** là ví dụ tự đặt, không lấy từ val/test/multi-hop (như quy tắc của judge), để tránh rò rỉ. Các câu mhf_017, drug_3751 chỉ dùng để giải thích trong tài liệu này.
- **Phiên bản** `suff-v1` trong `src/prompts.py`; khóa cache = (question_idx, băm ngữ cảnh, phiên bản). Cache riêng `outputs/sufficiency_cache.sqlite`.
- **Xếp lô:** lô 5 mục (ngữ cảnh B2 dài trung vị 4.509 ký tự, tối đa 6.473; lô 5 khoảng 23 nghìn ký tự). Không lô nào có hai ngữ cảnh của cùng một câu hỏi (dùng lại `make_batches` của `scripts/run_judge.py`), để bộ chấm không so B2 với Full.
- **Code:** tham số hóa `judge_items` trong `scripts/run_judge.py` (hàm tạo prompt, hàm đọc kết quả, phiên bản, bảng cache), giữ mặc định để judge cũ chạy y hệt; test cũ phải qua nguyên vẹn. Thêm `scripts/run_sufficiency.py` mỏng gọi lại các hàm đó.

### 3.3 Kiểm bộ chấm bằng chấm tay (trên dev)

- 40 mục từ dev, phân tầng 10 mục mỗi ô (đoạn thô: B2, B2g; hoặc tóm tắt: Full, Fullg) × (`DU` hoặc `KHONG_DU` theo bộ chấm), lấy ngẫu nhiên seed 42. Ô nào không đủ 10 mục (đoạn thô `KHONG_DU` có thể hiếm, vì độ phủ B2 trên val là 0,95) thì lấy hết, phần thiếu bù vào ô cùng loại ngữ cảnh. Người chấm không thấy nhãn của bộ chấm. Loại ngữ cảnh (đoạn thô hay tóm tắt) tự lộ qua văn phong, không che được: ghi vào hạn chế.
- Người chấm: Tuấn (Nhật đang chấm R1). Dùng cùng định nghĩa ở 3.2.
- **Ngưỡng dùng:** kappa người–máy ở `du` ≥ 0,6. Dưới ngưỡng: sửa prompt **một lần** trên dev (`suff-v2`), chấm lại 40 mục dev mới. Vẫn dưới ngưỡng: GĐ5 chỉ báo mô tả, không kiểm định.
- `loai` báo tỉ lệ đồng ý riêng, không đặt ngưỡng (ba lớp, ít mẫu).

### 3.4 Phép so chính (Holm trong nhóm 3, đặt trước)

| Mã | Phép so | Tập | Kiểm định |
|---|---|---|---|
| C1 | P(đủ): B2 → Full | test 400 | McNemar chính xác trên nhãn `du` |
| C2 | Tỉ lệ ĐÚNG: B0 → Full, trên S = {câu có ngữ cảnh Full `KHONG_DU`} | test 400 | McNemar chính xác trên nhãn judge; Δ kèm CI bootstrap ghép cặp |
| C3 | P(đủ): B2g → Fullg | multi-hop eval 120 | McNemar chính xác trên `du` |

Báo cả tập đủ và tập sạch (`qa_errors_final.json`), như mọi bảng khác. Số chính là tập đủ.

**Mô tả (không kiểm định chính):** C2 tách theo nguồn của sự không đủ: S' = {B2 `DU`, Full `KHONG_DU`} (không đủ **do nén**) và S \ S' (truy xuất đã trượt sẵn). Kết luận về tác hại của **tóm tắt** dựa trên S'; C2 dùng cả S để đủ cỡ mẫu. Đối chứng B0 → B2 trên {B2 `KHONG_DU`}; H3 (tỉ lệ ĐÚNG khi cả hai `DU`); H4 (phân bố `loai`); tỉ lệ ĐÚNG theo `loai`; B0 → Fullg trên {Fullg `KHONG_DU`} ở multi-hop.

**Cỡ mẫu (ước thô, chưa biết trước):** nếu khoảng 25–35% ngữ cảnh Full không đủ thì S có 100–140 câu; với McNemar, chênh lệch khoảng 12–15 điểm mới có khả năng đạt ý nghĩa (tùy số câu bất đồng). Nếu S dưới 40 câu, C2 chỉ báo mô tả.

### 3.5 Bảng quy lỗi (P3, mô tả)

Mỗi câu Full **không ĐÚNG** trên test 400 được gán **một** nguồn, xét theo thứ tự:
1. **Lỗi dữ liệu:** có trong `qa_errors_final.json`.
2. **Ngữ cảnh truy xuất đã không đủ:** ngữ cảnh B2 `KHONG_DU` (truy xuất trượt, hoặc đoạn đúng có mà không đủ ý).
3. **Nén – thiếu / rời rạc / sai lệch:** B2 `DU`, Full `KHONG_DU`, tách theo `loai`.
4. **Sinh / suy luận:** Full `DU` mà vẫn không ĐÚNG.

Lỗi judge không gán theo từng câu; ước bằng tỉ lệ bất đồng người–judge của R1 và ghi cạnh bảng. Cùng bảng cho B2 để so.

## 4. Quy trình để kết quả hợp lệ

1. Viết prompt `suff-v1`, code, test **trước** khi chạy trên bất kỳ dữ liệu nào.
2. Chạy dev (val 100 + multi-hop dev 60). Chỉ được sửa: lỗi định dạng; prompt một lần nếu kappa dưới ngưỡng (3.3). Không sửa vì kết quả H1–H4 trên dev đẹp hay xấu.
3. Ghi vào `experiment_plan.md` **trước khi chạy test**: commit hash của prompt và code, ba phép so C1–C3, luật P3, ngưỡng cỡ mẫu.
4. Chạy test 400 + multi-hop eval 120 **một lần**. Báo mọi kết quả, kể cả khi H2 bị bác.
5. Ghi rõ trong báo cáo: GĐ5 là phân tích sau khóa trên output đã có; test đã dùng cho các phép so trước; các số đã thấy trước ở mục 2.

## 5. Ngân sách và lịch

**Lượt gọi Gemini** (key thứ hai, 500 lượt/ngày, khoảng 1/3 lần gọi bị 503 và vẫn tính lượt):
- dev: (100 + 100 + 60 + 60) / 5 = 64 lô, khoảng 90 lượt kể cả gọi lại;
- xác nhận: (400 + 400 + 120 + 120) / 5 = 208 lô, khoảng 300 lượt.
Không cần GPU.

| Ngày | Việc |
|---|---|
| 19/12 | S1–S3: prompt, code, test; chạy dev |
| 20/12 | S4: chấm tay 40 mục dev, tính kappa; S5: đăng ký trước vào `experiment_plan.md`, commit |
| 20–21/12 | S6: chạy test + eval; S7: phân tích, bảng P3 |
| 22/12 | S8: cập nhật câu chuyện báo cáo; dự phòng |
| 24/12 | Bắt đầu viết báo cáo (R6) |

## 6. Rủi ro và cách xử lý

| Rủi ro | Xử lý |
|---|---|
| **Prompt trả lời không cho từ chối** ("nếu tài liệu không đủ thì trả lời bằng hiểu biết của bạn", `src/prompts.py`) | Không đo "từ chối hay khẳng định sai" kiểu Joren et al. Thay bằng so với B0: câu hỏi đúng là "ngữ cảnh không đủ có kéo xuống dưới mức tự trả lời không". Ghi lý do thiết kế trong báo cáo |
| Bộ chấm có thiên lệch: tóm tắt viết lại trơn tru có thể bị chấm "đủ" dễ hơn, hoặc khó hơn | Chấm tay 40 mục dev chia đều theo loại ngữ cảnh; báo kappa riêng cho B2 và Full |
| Bộ chấm thấy đáp án mẫu nên "đủ" phụ thuộc chất lượng đáp án mẫu | Báo cả tập sạch; đáp án mẫu là chuẩn như judge |
| S quá nhỏ | Ngưỡng 40 câu (3.4) |
| H2 đã có gợi ý từ dữ liệu test đã thấy | Khai ở mục 2; dùng Holm; báo đối chứng B2 |
| Cùng họ model cho judge và bộ chấm | Hai nhiệm vụ khác nhau (chấm câu trả lời / chấm ngữ cảnh), đầu vào khác nhau; nêu ở hạn chế |
| Hết lượt gọi | Cache theo mục; chạy lại chỉ chấm mục còn thiếu |

## 7. Phương án đã xét và loại khi rà soát kế hoạch

| Phương án | Vì sao loại |
|---|---|
| Đo "từ chối hay khẳng định sai" (Joren et al.) | Prompt trả lời bảo model dùng hiểu biết riêng khi tài liệu không đủ, nên từ chối gần như không xảy ra theo thiết kế; so với B0 đo đúng câu hỏi hơn |
| Đo mất liên kết bằng khớp chuỗi chủ thể / đối tượng của triple trong bản tóm tắt | Thử trên val: chỉ 6/100 câu rơi vào "còn đối tượng, mất liên kết", vì tóm tắt diễn đạt lại nên khớp chuỗi trượt. Thay bằng nhãn `ROI_RAC` của bộ chấm |
| Hiệu chỉnh độ bất định (logprob, ECE) | Phải sinh lại toàn bộ câu trả lời trên GPU; "độ tự tin" của câu trả lời tự do không có định nghĩa chuẩn |
| Bộ chọn dựa trên nhãn đủ / không đủ (selective generation) | Bộ chấm cần đáp án mẫu, không dùng được lúc suy luận; một bộ chấm không cần đáp án là phương pháp mới, trái GĐ4 Q1. Ghi làm hướng phát triển |
| Full-qf (tóm tắt theo câu hỏi) | Vẫn theo GĐ4 Q10 và luật 5.2, quyết định riêng. Nếu chạy, bộ chấm của GĐ5 chấm thêm ngữ cảnh Full-qf để xem tóm tắt theo câu hỏi có giảm `KHONG_DU` không; đó là phép can thiệp vào đúng nguyên nhân |

## 8. Đóng góp kỳ vọng và cách viết vào báo cáo

| Kết quả | Câu viết trong báo cáo |
|---|---|
| H1 đúng, H2 đúng | Tóm tắt nhiều tầng không chỉ làm mất bằng chứng; khi bằng chứng mất, bản tóm tắt trơn tru còn kéo câu trả lời xuống dưới mức không có ngữ cảnh. CLAIMS thiếu cơ chế an toàn kiểu tóm tắt rỗng của RECOMP |
| H1 đúng, H2 sai | Tóm tắt làm mất bằng chứng, nhưng khi mất thì model rơi về hiểu biết riêng, không bị kéo xuống dưới B0. Tác hại là mất thông tin, không phải gây hiểu nhầm |
| H1 sai | Tỉ lệ ngữ cảnh đủ không giảm; lỗi của Full nằm ở bước sinh câu trả lời trên bản tóm tắt, trái với chẩn đoán bằng độ phủ. Phải sửa câu chuyện GĐ3 |
| Mọi trường hợp | H4 + bảng P3 cho phân loại kiểu thiếu (thiếu / rời rạc / sai lệch) và tách lỗi theo nguồn, đúng yêu cầu "tách lỗi do thiếu dữ liệu với lỗi suy luận" |

**Đóng góp mới (nếu kết quả đứng):** (1) đo sufficiency trên ngữ cảnh đã tóm tắt; (2) phân loại kiểu thiếu do tóm tắt, gồm `ROI_RAC` mà độ đo từ vựng không thấy; (3) phép kiểm "tóm tắt không đủ so với không có ngữ cảnh" trên QA y khoa tiếng Việt.

**Không tuyên bố:** phát hiện tổng quát cho mọi hệ GraphRAG; độ chính xác bộ chấm như của Joren et al.; mức an toàn lâm sàng.

## 9. Việc cần làm

| Mã | Việc | GPU | Hạn |
|---|---|---|---|
| S1 | `src/prompts.py`: `SUFF_VERSION = "suff-v1"`, `sufficiency_prompt`, nhãn `SUFF_LABELS`, `SUFF_TYPES`; test định dạng prompt | Không | 19/12 |
| S2 | Tham số hóa `judge_items` (`scripts/run_judge.py`) không đổi hành vi judge cũ; `scripts/run_sufficiency.py`; test đọc kết quả, xếp lô, khóa cache | Không | 19/12 |
| S3 | Chạy dev; kiểm định dạng, đủ mục, không lô nào có hai ngữ cảnh của cùng câu hỏi | Không | 19/12 |
| S4 | Sheet chấm tay 40 mục dev (mù nhãn bộ chấm), Tuấn chấm; tính kappa | Không | 20/12 |
| S5 | Ghi đăng ký trước vào `experiment_plan.md` (commit hash, C1–C3, luật P3), commit | Không | 20/12 |
| S6 | Chạy test 400 + multi-hop eval 120 một lần | Không | 20–21/12 |
| S7 | `scripts/analyze_sufficiency.py`: C1–C3 + Holm, mô tả H3, H4, đối chứng, bảng P3; tập đủ và sạch; kèm test | Không | 21/12 |
| S8 | Cập nhật câu chuyện báo cáo, `vi_tri_output.md`; nhánh và PR | Không | 22/12 |

## 10. Kiểm mâu thuẫn với những gì đã chốt

| Đã chốt | GĐ5 có vi phạm không |
|---|---|
| GĐ3 4.2 / GĐ4: không sửa code, prompt, tham số của các cấu hình đã khóa | Không. Không sinh lại câu trả lời nào; chỉ chấm thêm ngữ cảnh đã có |
| GĐ4 Q1: không thêm phương pháp | Không. Bộ chấm là công cụ đo, không phải cấu hình trả lời |
| GĐ4 Q7, Q9: không dựng dữ liệu mới | Không. Dùng đúng các tập đã có và cách chia dev / xác nhận đã có |
| GĐ4 Q10: Full-qf tạm không chạy | Giữ nguyên; GĐ5 chỉ ghi cách nối nếu sau này mở lại |
| `docs/judge.md`: không đổi tiêu chí judge sau khi thấy kết quả | Không đổi judge. Bộ chấm mới có phiên bản riêng, viết trước khi chạy |
| Quy tắc dự án: cache mọi output LLM, chạy thử trước khi chạy toàn bộ | Cache riêng; dev đóng vai lượt chạy thử |
| Đề tài: "đồ thị cục bộ + cơ chế tóm tắt nhiều tầng" | Khớp. GĐ5 đo trực tiếp cơ chế tóm tắt nhiều tầng của CLAIMS (bản tóm tắt S8 là ngữ cảnh được chấm), không chuyển trọng tâm sang truy xuất như Ours |

## 11. Tiến độ và quyết định khi thực hiện

**Làm rõ định nghĩa ở 3.2, chốt trong prompt `suff-v1` trước khi chạy bất kỳ dữ liệu nào** (commit `191b592`; kế hoạch bản 1 chưa nói rõ các trường hợp này):
- Ngữ cảnh có cả ý đúng lẫn câu mâu thuẫn trực tiếp về **chính đối tượng được hỏi**: `KHONG_DU`, `SAI_LECH`. Khớp judge (câu trả lời mâu thuẫn với đáp án mẫu thì không ĐÚNG). Thông tin về đối tượng khác không phải mâu thuẫn.
- Nhiều loại cùng khớp thì lấy theo thứ tự `SAI_LECH` → `ROI_RAC` → `THIEU`.
- Multi-hop `DU` cần cả câu nối tới thực thể ẩn và thông tin được hỏi về nó. Có thông tin mà thiếu câu nối là `ROI_RAC` (kiểu mhf_017).
- `ly_do` chép cụm từ trong ngữ cảnh chứa ý chính, để kiểm lại được.
- Mẫu chấm tay: 40 câu hỏi khác nhau (người chấm không gặp hai ngữ cảnh của cùng một câu).

| Mã | Trạng thái (21/12) |
|---|---|
| S1, S2 | Xong, commit `191b592`; khóa cache của judge cũ không đổi (1.380/1.380 câu trả lời kiểm vẫn khớp) |
| S3 | Xong: 320/320 mục, 64 lô, 70 lượt gọi, 1 lô sai định dạng (gọi lại được), không lô nào có hai ngữ cảnh của cùng câu hỏi. Bản in dev `outputs/phan_tich/analyze_sufficiency_dev_2112.txt`, chỉ để chạy thử |
| S4 | Xong, hai vòng (11.1); vòng 2 kappa 0,875. Đoạn thô chỉ có 7 mục `KHONG_DU` trong cả dev (lấy hết, bù 3 mục `DU`) |
| S5, S6 | Xong: đăng ký trước commit `3d9d0f7`; chạy một lần, 367 lượt gọi qua hai key |
| S7 | Code và test xong (`scripts/analyze_sufficiency.py`), commit `5a18f1d` trước khi xem kết quả dev; bảng phân rã thêm sau khi xem test (mô tả) |

### 11.1 Vòng chấm tay 1 và `suff-v2` (21/12)

- **Kết quả vòng 1** (Tuấn chấm 40 mục, `python -m scripts.check_sufficiency score v1`): đồng ý 0,775, **kappa 0,514, dưới ngưỡng 0,6** (đoạn thô 0,494, tóm tắt 0,500). 9 mục lệch: 8 mục máy `KHONG_DU` mà người `DU`, 1 mục ngược lại. `suff-v1` quá chặt: bỏ sót câu có sẵn trong ngữ cảnh, và không áp quy tắc nửa danh sách.
- **Sửa một lần theo luật 3.3.** Tiêu chí giữ nguyên, chỉ đổi cách hỏi: model tách ý chính của đáp án mẫu, chép bằng chứng cho từng ý và cho biết có gắn đúng đối tượng không (multi-hop thêm câu nối, và câu mâu thuẫn nếu có). Nhãn `du`, `loai` do code tính theo luật cố định (`verdict` trong `scripts/run_sufficiency.py`). Lô 3 mục thay cho 5. Đây là lần sửa duy nhất được phép.
- **Vòng 2:** 40 mục dev mới, không trùng câu hỏi với vòng 1. Dưới 0,6 thì GĐ5 chỉ báo mô tả, không kiểm định.
- **Chạy lại dev bằng `suff-v2`:** 320/320 mục, 112 lượt gọi, 1 lô sai định dạng (gọi lại được). 707/718 đoạn trích khớp nguyên văn ngữ cảnh, 9 gần đúng, 2 lạ. Trên 40 mục vòng 1: kappa 0,75, chỉ tham khảo vì đã xem các mục này khi sửa. Đoạn thô `KHONG_DU` chỉ có 5/160 trên dev, nên kappa riêng cho đoạn thô không ổn định; ngưỡng áp cho kappa chung như 3.3.
- **Kết quả vòng 2:** đồng ý 0,950, kappa 0,875, đạt ngưỡng (bản in `outputs/phan_tich/check_sufficiency_v2.txt`). Tuấn xác nhận tự chấm cả hai vòng. Đăng ký trước (S5): `docs/experiment_plan.md`, mục "Đăng ký trước GĐ5".
## 12. Kết quả xác nhận (21/12, chạy một lần)

Tái lập: `python -m scripts.analyze_sufficiency --set confirm`; bản in `outputs/phan_tich/analyze_sufficiency_confirm_2112.txt`. Chấm đủ 1.040/1.040 mục, không lô nào sai định dạng, 1.837/1.864 đoạn trích khớp nguyên văn. C1–C3 tính lại bằng code độc lập: khớp.

### 12.1 Ba phép so chính (Holm trong nhóm 3)

| Phép so | n | Trước → sau | Δ [CI 95%] | Chỉ trước / chỉ sau | p Holm | Tập sạch |
|---|---|---|---|---|---|---|
| **C1** P(đủ) B2 → Full, test | 400 | 0,948 → 0,677 | −0,270 [−0,315, −0,223] | 113/5 | < 0,0001 | −0,256, p Holm < 0,0001 |
| **C2** ĐÚNG B0 → Full trên S, test | 129 | 0,233 → 0,318 | +0,085 [+0,008, +0,171] | 10/21 | 0,071 | +0,067, p Holm 0,29 |
| **C3** P(đủ) B2g → Fullg, multi-hop eval | 120 | 0,967 → 0,342 | −0,625 [−0,708, −0,533] | 75/0 | < 0,0001 | (tập sạch chỉ áp cho test) |

- **H1 được xác nhận** ở cả hai tập. Tóm tắt nhiều tầng làm ngữ cảnh thành không đủ ở 113/400 câu một bước và 75/120 câu multi-hop.
- **H2 bị bác.** Trên các câu tóm tắt không đủ, Full không thấp hơn B0; chênh lệch còn theo chiều ngược lại nhưng không có ý nghĩa (p 0,071). Không viết "Full tốt hơn B0 khi ngữ cảnh không đủ".
- Hàng áp dụng ở mục 8: "H1 đúng, H2 sai". Tác hại là mất thông tin, không phải kéo xuống dưới mức không có ngữ cảnh.

### 12.2 Mô tả (p chưa hiệu chỉnh)

- **Phân rã khoảng cách** (thêm sau khi xem kết quả test; tổng các phần bằng đúng khoảng cách chung):

  | | Tổng | Nén làm mất (S') | Cả hai đủ | Cả hai không đủ | Chỉ tóm tắt đủ |
  |---|---|---|---|---|---|
  | B2 → Full, test | −19,5 điểm | **−12,5** (113 câu) | **−5,5** (266 câu) | −1,2 (16) | −0,2 (5) |
  | B2g → Fullg, multi-hop eval | −35,0 điểm | **−30,0** (75 câu) | −3,3 (41 câu) | −1,7 (4) | 0 (0) |

- **H3 không đúng như dự đoán.** Khi cả hai ngữ cảnh đều đủ, Full vẫn kém B2: 0,853 → 0,771, Δ −0,083 [−0,143, −0,026], 43/21, p 0,008 (tập sạch −0,085, p 0,008; multi-hop −0,098, 41 câu, p 0,34). Mất thông tin giải thích khoảng 2/3 khoảng cách trên test, không phải toàn bộ. Phần còn lại có thể do tóm tắt làm loãng hoặc thêm chi tiết sai, hoặc do bộ chấm hơi dễ với tóm tắt (cả hai mục lệch ở vòng 2 đều theo chiều này); chưa tách được hai khả năng.
- **S' riêng:** B0 → Full 0,248 → 0,354 (9/21, p 0,043); cũng trên S', B2 đạt 0,796. Multi-hop S': 0,080 → 0,227 (2/13, p 0,007), B2g 0,707. Bản tóm tắt thiếu vẫn giữ được một phần thông tin.
- **Đối chứng:** B0 → B2 khi B2 không đủ: 0,143 → 0,429 (21 câu, p 0,07). Ngữ cảnh thô không đủ cũng không gây hại.
- **H4:** thiếu do tóm tắt chủ yếu là `THIEU`: Full 118/129 (0,91), `ROI_RAC` 8 (0,06), `SAI_LECH` 3 (0,02); Fullg 73/79 và 6. Giả thuyết "rời rạc và sai lệch là đặc trưng của tóm tắt" không được ủng hộ: `SAI_LECH` ở B2 còn chiếm tỉ lệ cao hơn (5/21), dù 4/5 câu đó là lỗi dữ liệu.
- **Ví dụ sai lệch thật (định tính):** drug_333 (nguồn nói thuốc không ảnh hưởng lái xe, tóm tắt chỉ giữ "có thể gây buồn ngủ") và drug_9595 (nguồn cho phép dùng Dentanalgi khi cho con bú, tóm tắt thêm "không được khuyến nghị"). B2 đúng, Full sai ở cả hai câu. Hiếm nhưng đáng nêu vì liên quan an toàn thuốc. *(Bổ sung 21/12, GĐ6: đối chiếu đoạn nguồn thấy đây là lỗi gán nhầm giữa các thuốc. Trong 5 đoạn, "buồn ngủ" chỉ có ở đoạn của thuốc khác, không có ở đoạn Acemol; câu cấm khi cho con bú và "betamethason" thuộc về Dexlacyl.)*

### 12.3 Quy lỗi trên test (P3)

| Nguồn | B2 (74 câu không ĐÚNG) | Full (152 câu không ĐÚNG) |
|---|---|---|
| Lỗi dữ liệu | 40 (54%) | 53 (35%) |
| Truy xuất không đủ | 3 (4%) | 5 (3%) |
| Nén: `THIEU` / `ROI_RAC` / `SAI_LECH` | – | 47 (31%) / 4 (3%) / 2 (1%) |
| Sinh / suy luận (gồm cả lỗi judge) | 31 (42%) | 41 (27%) |

Bất đồng người–judge ở ĐÚNG/không là 5,8% trên câu một bước (R1), nên một phần của hàng cuối là lỗi judge.

### 12.4 Giới hạn

- Phân tích sau khóa trên output đã có; test đã dùng cho các phép so trước.
- Bộ chấm được một người kiểm trên 40 mục dev (kappa 0,875), chưa kiểm trên test. 3 trong 5 câu "B2 không đủ, Full đủ" là nhiễu của bộ chấm khi đọc bằng chứng (disease_14883, drug_1394, medicine_4349: chấp nhận diễn đạt gần đúng ở tóm tắt); quá ít để đổi C1.
- 20 mục đoạn thô ở vòng 2 đều `DU`, nên khả năng nhận ra đoạn thô `KHONG_DU` chỉ được kiểm ở vòng 1, với `suff-v1`.
- C2 chọn câu theo nhãn của bộ chấm; prompt trả lời cho phép dùng hiểu biết riêng khi tài liệu không đủ.

### 12.5 Câu chuyện báo cáo sau GĐ5

Tóm tắt nhiều tầng của CLAIMS làm mất bằng chứng cần để trả lời ở hơn 1/4 câu một bước và gần 2/3 câu multi-hop, dù cùng 5 đoạn đầu vào. Mất mát này chiếm khoảng 2/3 khoảng cách B2–Full trên test và khoảng 6/7 khoảng cách B2g–Fullg. Nó làm mất lợi ích của truy xuất chứ không kéo câu trả lời xuống dưới mức không có ngữ cảnh. Phần thiếu chủ yếu là thông tin bị bỏ hẳn, không phải mất liên kết. S8: PR #29, kết quả trên Drive (`docs/vi_tri_output.md`).
