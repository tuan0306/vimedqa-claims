# Giai đoạn 4: Rà soát sau GĐ3 và quyết định hướng đi

**Trạng thái:** ĐÃ DUYỆT 18/12 khuya (bản 3.4): Tuấn yêu cầu thực hiện R1–R4 và các quyết định bổ sung Q12–Q15 (mục 3.1).

**Lịch sử bản:**
- **Bản 1:** cải tiến "câu hỏi phụ cho bước nhảy", kèm dựng tập đánh giá mới.
- **Bản 2:** hủy bản 1 sau khi phát hiện bước nhảy không cần CLAIMS (mục 2.1).
- **Bản 3:** thêm kiểm khả thi ngân sách hẹp (mục 5.1), đánh giá lại lựa chọn dữ liệu (mục 7), chốt các quyết định Q8–Q10. Sửa câu chữ ở mục 2.1.
- **Bản 3.1 (rà soát lần 2):** sửa các chỗ nói quá hoặc mượn số của tập khác.
  - 2.1: "không cần" thay cho "không phải từ".
  - 2.2: B2g không phải trần.
  - 5.1: thêm hạn chế độ phủ thiên vị đoạn gốc; số hạng đoạn đúng đo trên chính val.
  - Q10: không còn khẳng định "không thể vượt B2".
  - 7.1: thêm ViHERMES; sửa ngày quyết định dựng tập multi-hop.
  - 7.2: mô tả đúng ngưỡng nén 2k của bài báo.
  - Q11: tên gọi phương pháp trong báo cáo.
- **Bản 3.2 (rà soát lần 3):**
  - Mô tả thiết lập bài báo theo đúng phụ lục A.1 (3 tài liệu mỗi nguồn, đoạn ≤ 1.024 token; bài báo không nêu tổng độ dài ngữ cảnh).
  - R5: thêm số lượt judge đúng và ràng buộc khi sinh lại Ours.
  - Mục 4: số multi-hop 180 câu.
  - 7.1: không gán cho nhóm một lần tìm dữ liệu không có ghi chép.
  - Vị trí bảng 5.1: Appendix (yêu cầu giảng viên cho phép).
  - Kiểm `make_human_check` chạy được trên output hiện có (32 tầng một bước, 21 tầng multi-hop).
- **Bản 3.3 (rà soát lần 4):**
  - 2.1: đo biến thể chỉ khớp tên nút đồ thị theo cùng cách đếm (dev 23/60, eval 46/120), thay cho số 69/180 đếm khác cách.
  - Mục 4: ngưỡng nén 2k gần như không bị chạm (1/100 câu val), không phải "dưới ngưỡng".
  - 5.1: "1–2 đoạn"; bỏ câu khẳng định điều kiện thắng của bài báo.
  - Hàng Full-qf ở mục 5 khớp với Q10.
  - Limitations: thêm việc mở rộng lưới M, N sau khi xem dev.
  - Rút kinh nghiệm: ghi đúng mốc dữ liệu cho phép kiểm.
- **Bản 3.4 (18/12 khuya, sau khi duyệt):** thêm Q12–Q15 (mục 3.1): đặt lại câu hỏi nghiên cứu, đưa Fullg so với B2g lên bảng chính, thêm phép chia theo hạng đoạn đúng (R8), chốt Hướng phát triển. Sửa mục 4 cho khớp. Ghi trạng thái R1, R2, R3, R7.

**Kết luận một dòng:** không thêm phương pháp mới, không dựng dữ liệu mới. Thêm **một phép ablation quy công** cho Ours GĐ3 và **một bảng giải thích vì sao kết quả khác bài báo**, sửa câu chuyện báo cáo cho khớp bằng chứng, rồi dồn sức vào chấm tay kiểm judge, ví dụ định tính và báo cáo.

---

## 1. Hiện trạng (đã kiểm 18/12 tối)

- `main` ở `d60d4d8` (merge PR #25), cây làm việc sạch trước khi viết file này (file này chưa commit). Bảng tái lập bằng `python -m scripts.<analyze_test | analyze_multihop | analyze_loss | analyze_hop_eval | run_metrics>`.
- Kết quả đã khóa (tỉ lệ ĐÚNG, judge-v2):
  - **Test 400:** B2 0,815 (B2-gd3 0,818), Full 0,620, H 0,797, Ours 0,818, B\* 0,887.
  - **Multi-hop eval 120:** Full 0,183, B2-gd3 0,242, Ours 0,467, B2+hop+S 0,475.
- Phép so đã khóa:
  - B2 → Full −0,195 (p Holm < 0,0001);
  - Ours vs B2-gd3: test Δ 0,000; multi-hop eval +0,225 (p Holm 0,0001);
  - Ours vs Full: multi-hop eval +0,283 (p Holm < 0,0001).
- Test 400 và multi-hop eval 120 đã dùng cho lượt đánh giá đã khóa. Dev (val 100 + multi-hop dev 60) đã dùng để chọn M, N, Q.

## 2. Phát hiện khi rà soát

### 2.1 Bước nhảy của Ours không cần đến CLAIMS

`src/hop.py::link_docs` quét **văn bản claim** để tìm keyword của bài khác. Nó không dùng cạnh, nút sau gộp UPGMA, claim of interest hay tóm tắt. Đối chứng cần hỏi: nếu quét thẳng 5 đoạn B2 (không tách claim) bằng đúng hàm đó thì sao?

Bài ẩn có trong 10 bài ứng viên đầu (cùng chỉ mục keyword, cùng luật loại keyword trong câu hỏi và bài đã có):

| | Quét claim (Ours) | Quét đoạn gốc (P-hop) | Chỉ tên nút đồ thị | Claim ∩ đoạn gốc | Chỉ claim | Chỉ đoạn gốc | Không cái nào (claim, đoạn gốc) |
|---|---|---|---|---|---|---|---|
| Dev 60 | 54 (top-3: 36) | **57** (top-3: 39) | 23 | 53 | 1 | 4 | 2 |
| Eval 120 | 112 (top-3: 69) | **114** (top-3: 70) | 46 | 107 | 5 | 7 | 1 |

Quét claim và quét đoạn gốc gần như tương đương; quét đoạn gốc còn nhỉnh hơn. Cách duy nhất thực sự dùng đồ thị là khớp keyword với tên **nút đồ thị** (tên nút và các tên được gộp vào nút sau UPGMA, đồ thị trong `outputs/graphs/Full_multihop.jsonl`, dựng trên đúng 5 đoạn B2 ở 180/180 câu; xếp theo bậc nút). Cách này kém hẳn: 23/60 và 46/120, khoảng 3 ứng viên mỗi câu, khớp với số thô 69/180 ở GĐ3 (`giai_doan_3/README.md`, 1.6). Lý do chưa phân tích kỹ. GĐ3 1.6 ghi tên thực thể ẩn "là nút đồ thị" ở 160/180 câu, nhưng ở đây đòi tên nút (hoặc tên đã gộp) **trùng khớp** keyword sau chuẩn hóa. Tên nút thường là cụm dài hơn hoặc khác keyword (ví dụ nút "có kèm hoặc không kèm chảy máu tiêu hóa"), nên khả năng cao chênh lệch đến từ cách đặt tên nút khi tách triple, chứ không phải đồ thị thiếu thông tin. Cách liên kết theo nút do nhóm cài để kiểm, không phải thiết kế của bài báo (bài báo không có bước truy xuất lại).

**Hệ quả:**
- Mức tăng +0,225 của Ours trên multi-hop đến từ việc **mở rộng truy xuất theo tên bài được nhắc trong văn bản đã truy xuất**. Ours có dùng lớp claim để tìm tên đó, nhưng bảng trên cho thấy bước này **không cần** lớp claim hay đồ thị: quét đoạn gốc cho ứng viên tương đương. Tóm tắt nhiều tầng không tham gia vào Ours.
- Bảng trên so ở **mức bài ứng viên**. Mức câu trả lời của P-hop chưa đo (Q3); kỳ vọng gần Ours vì ứng viên gần như trùng, nhưng chưa phải số đo.
- Điều này khớp với cách dựng tập: cặp bài được ghép vì đoạn của bài được nêu tên nhắc tới thực thể chính của bài ẩn (`multihop_generation.md`); 35/36 câu Ours thắng có thực thể ẩn xuất hiện nguyên văn trong claim.
- Câu đang định viết vào báo cáo, *"đồ thị cục bộ có ích khi dùng để tìm bằng chứng còn thiếu"*, **không được bằng chứng ủng hộ** và phải sửa (mục 4).

Số trên eval 120 ở đây là **phân tích quy công sau khi đã khóa**: không chọn hay sửa gì của Ours, chỉ giải thích mức tăng. `giai_doan_3/README.md` mục 8 đã dự kiến một kiểm tra độ bền cùng loại (biến thể chỉ khớp tên nút đồ thị). P-hop (quét đoạn gốc) là phép **thêm sau khi khóa**, và phải ghi đúng như vậy trong báo cáo.

### 2.2 Chỗ mất còn lại của Ours nằm ở bước chọn đoạn (dev)

Trên dev 60:
- Bài ẩn có trong 10 ứng viên ở 54 câu, nhưng đoạn ẩn chỉ vào 3 đoạn được chọn ở 38 câu.
- Khi có đoạn ẩn trong ngữ cảnh (38 câu), Ours đạt 0,763, ngang B2g (0,737). B2g có đủ hai đoạn bằng chứng kèm 3 đoạn nhiễu, nên là mốc tương đương điều kiện, không phải trần (B\* trên cùng 38 câu: 0,895). B2g và Ours sinh ở hai lượt vLLM khác nhau; chỉ dùng như chẩn đoán.

Đây là lý do bản 1 nhắm vào bước chọn đoạn. Nhưng bước này cũng không liên quan đến CLAIMS (mục 5).

## 3. Các quyết định

| Mã | Quyết định | Lý do |
|---|---|---|
| **Q1** | **Không** phát triển thêm phương pháp (hủy bản 1). | Mọi đòn bẩy còn lại nằm ở truy xuất nhiều bước tổng quát, không thuộc cơ chế của đề tài (đồ thị cục bộ + tóm tắt nhiều tầng). Cải tiến thêm chỉ làm báo cáo trôi khỏi đề tài, và phải dựng tập đánh giá mới (tốn ít nhất 2 ngày) ngay trước lúc viết. |
| **Q2** | **Bắt buộc** thêm ablation **P-hop**: như Ours nhưng `link_docs` quét 5 đoạn B2 thay cho claim. Báo **ở mức truy xuất** (bảng 2.1, không tốn GPU). | Không có phép này thì báo cáo quy nhầm mức tăng cho đồ thị; người chấm hỏi "claim có cần không" là không trả lời được. |
| **Q3** | P-hop **ở mức câu trả lời** là tùy chọn, chỉ làm khi R1–R4 xong và còn GPU, judge. Nếu làm thì chạy trên multi-hop eval 120 và dev 60, cùng lượt với một lần sinh lại Ours để cùng lô vLLM. Ghi rõ là **ablation sau khóa, khám phá**, không đưa vào phép so chính. | Ứng viên gần như trùng (107/120 câu cùng có bài ẩn), nên kỳ vọng kết quả gần Ours. Số mức truy xuất đã đủ cho kết luận. |
| **Q4** | Sửa câu chuyện báo cáo (mục 4). Kết quả đã khóa giữ nguyên, chỉ đổi cách diễn giải. | Báo cáo phải khớp bằng chứng. |
| **Q5** | Làm ngay chấm tay mù kiểm judge: `python -m scripts.make_human_check --n 120 --n-multihop 60` từ output GĐ3, đưa lên `cham_tay/`, giao Nhật; `key.json` không giao. | Lỗ hổng lớn nhất còn lại; mọi số chính dựa vào judge. |
| **Q6** | T9 (ví dụ định tính) thêm một ví dụ "chỉ đoạn gốc tìm ra cầu nối" từ dev, minh họa 2.1. | Định tính phải phản ánh đúng phát hiện quy công. |
| **Q7** | Không dựng tập đánh giá mới. | Chỉ cần khi có phương pháp mới phải chọn tham số (Q1 đã hủy). Ablation Q2 không chọn gì nên dùng tập đã có là hợp lệ, miễn ghi là phân tích sau khóa. |
| **Q8** | **Không chạy** thiết lập ngân sách ngữ cảnh hẹp. **Đưa bảng 5.1 vào báo cáo** như bằng chứng vì sao kết quả khác bài báo. | Ước trên val (không tốn GPU): ở mọi ngân sách từ 512 token, B2 bị cắt vẫn phủ đáp án nhiều hơn tóm tắt CLAIMS không bị cắt (0,88 so với 0,76). Đoạn đúng đứng hạng 1 ở 81/100 câu val nên cắt đuôi gần như không mất gì. Độ phủ thiên vị đoạn gốc (5.1, hạn chế), nhưng judge trên val cùng chiều (B2 0,81, Full 0,64). |
| **Q9** | **Không dựng** tập multi-hop mới "để claim có tác dụng". | Mục 7.2: không có gì bảo đảm thắng; chọn tiêu chí theo phương pháp là dựng tập để thắng; nguồn dữ liệu có lẽ hiếm hiện tượng cần thiết; tốn 2–3 ngày đúng lúc viết báo cáo. |
| **Q10** | **Không chạy** Full-qf. Chỉ mở lại nếu Tuấn quyết định và còn quota sau R1–R4. Khi mở lại phải theo luật ở mục 5.2. | Đúng đề tài nhất. Nhưng tóm tắt được dựng từ chính 5 đoạn B2, nên không thể chứa nhiều thông tin đáp án hơn B2 (độ phủ B2 0,95). Đường duy nhất để vượt B2 là lọc nhiễu, mà khoảng trống B2 → B\* trên val chỉ 6 điểm (0,81 → 0,87). Mức lợi kỳ vọng nhỏ so với 3–4 giờ GPU; kết luận báo cáo không đổi dù kết quả thế nào. |
| **Q11** | Trong báo cáo **không gọi** Ours là cải tiến "của CLAIMS" theo nghĩa nhờ đồ thị. Mô tả đúng: "B2 + bước nhảy theo tên bài được nhắc trong claim", kèm dòng P-hop cho thấy quét đoạn gốc cho kết quả tương đương. Tên làm việc "CLAIMS-Hop" chỉ dùng nội bộ. | Tên gọi gợi ý đồ thị đóng góp, trái với 2.1. |

### 3.1 Quyết định bổ sung (18/12 khuya, sau khi duyệt)

| Mã | Quyết định | Lý do |
|---|---|---|
| **Q12** | Câu hỏi nghiên cứu trong báo cáo đặt lại thành: *"Cơ chế đồ thị cục bộ + tóm tắt nhiều tầng của CLAIMS có chuyển sang QA y khoa tiếng Việt ngữ cảnh ngắn không, và nếu không thì thông tin mất ở đâu?"* (nghiên cứu chuyển giao + chẩn đoán). Không viết "CLAIMS giúp khi nào" như thể đã tìm ra điều kiện CLAIMS giúp. | Kết quả mới trả lời được vế "khi nào **không** giúp" và "mất ở đâu"; câu hỏi cũ hứa nhiều hơn bằng chứng. Khớp câu chuyện 08/12 (không đặt mục tiêu "CLAIMS tốt hơn"). |
| **Q13** | Đưa **Fullg so với B2g** lên bảng multi-hop chính, ghi rõ là **phép khám phá** (ngoài nhóm Holm đã đặt trước 17/12). Số đã có, không chạy gì thêm: 180 câu B2g 0,722, Fullg 0,372 (chỉ B2g đúng 71, chỉ Fullg đúng 8, p < 0,001); eval 120: 0,708 và 0,358. Cả hai cùng lượt Kaggle `vimedqa-05-multihop` v2. | Đây là phép kiểm công bằng nhất cho luận điểm "đa tài liệu" của bài báo: có đủ đoạn của cả hai bài, câu hỏi cần ghép hai bài, CLAIMS vẫn thua 35 điểm. Trần cho mọi biến thể tóm tắt trên cùng đoạn là lọc nhiễu, B2g → B\* chỉ khoảng 5 điểm (0,722 → 0,772). |
| **Q14** | Thêm **R8**: so Full với B2 trên test 400 theo hạng của đoạn đúng trong 5 đoạn B2 (hạng 1 / hạng 2–5 / không có), dùng nhãn judge đã có. Ghi là **phân tích sau khóa, khám phá**; không chọn hay sửa gì. | Chỗ duy nhất CLAIMS có thể giúp trên câu một bước là khi đoạn đúng không đứng đầu (bảng 5.1 cho thấy đoạn hạng 1 làm cắt đuôi gần như không mất gì). Không tốn GPU. Kết quả nào cũng báo. |
| **Q15** | Hướng phát triển trong báo cáo gồm 3 ý: (1) cầu nối không xuất hiện nguyên văn (đồng tham chiếu, diễn đạt khác), nơi đồ thị có thể hơn quét chữ; (2) tóm tắt theo câu hỏi (Full-qf, 5.2); (3) dữ liệu nhiều tài liệu dài, vượt cửa sổ, và dữ liệu nhiều bước có cấu trúc như ViHERMES (Nguyen et al., ACIIDS 2026, arXiv:2602.07361; repo `ura-hcmut/ViHERMES`). Chọn đoạn cho bước nhảy (Self-Ask, i-MedRAG) nhắc một dòng. **Không** chuyển sang ViHERMES trong đồ án. | (1) là đường duy nhất kiểm được đồ thị có ích không, nối thẳng với P-hop; ViHERMES lệch miền (quy định y tế), câu hỏi cũng do LLM sinh, tốn 2–3 ngày đúng lúc viết báo cáo; chưa kiểm kích thước, license. |

### Kiểm tra mâu thuẫn với những gì đã chốt

| Đã chốt | Quyết định này có vi phạm không |
|---|---|
| GĐ3 4.2: sau eval không sửa code, prompt, tham số của Ours | Không. Ours và mọi phép so đã khóa giữ nguyên. P-hop là **thêm** một đường liên kết, không đổi `link_docs` cũ. |
| `experiment_plan.md`, quyết định 17/12 điểm 7: không chỉnh thêm prompt hay tham số | Không. Không có prompt mới. |
| Câu chuyện chính 08/12: trả lời "CLAIMS giúp khi nào?", không đặt mục tiêu "CLAIMS tốt hơn" | Khớp, và còn rõ hơn: trên dữ liệu này đồ thị và tóm tắt không giúp; thứ giúp là lấy thêm bằng chứng xuyên bài. |
| GĐ3 README: mục 2 điểm 3 ("CLAIMS phát hiện được bước nhảy nhưng không dùng nó"), mục 3 ("đồ thị claim cục bộ đóng vai trò bộ phát hiện thực thể cầu nối"), mục 9 (thông điệp "đồ thị của nó lại chứa đúng cầu nối") | **Phải sửa câu chữ** thành "lớp claim của CLAIMS chứa cầu nối, nhưng văn bản gốc cũng chứa, nên phát hiện cầu nối không cần đồ thị". Ghi chú thêm vào README GĐ3 khi Tuấn duyệt; không xóa câu cũ, ghi "sửa 19/12" bên cạnh để giữ lịch sử. |
| Ghi nhớ của nhóm "không thêm thí nghiệm mới" | Q2 và bảng 5.1 không cần GPU; Q3 là tùy chọn và nhỏ; Q8–Q10 đều là không chạy. |
| Lựa chọn dữ liệu 08/12 (ViMedAQA, câu chuyện "CLAIMS giúp khi nào?") | Giữ nguyên. Mục 7 ghi lý do và cách trình bày. |

## 4. Câu chuyện báo cáo sau khi sửa

1. **CLAIMS gốc trên ViMedAQA (một bước) kém B2** 19,5 điểm. Nguyên nhân đo được:
   - nén khi không có áp lực độ dài: 5 đoạn khoảng 1,5k token; bước nén KMeans của bài báo (khi tổng tóm tắt con vượt 2k token) chỉ xảy ra ở 1/100 câu val;
   - tóm tắt theo tầng làm rơi chi tiết theo độ sâu (99% → 20%);
   - độ phủ đáp án 0,95 → 0,76.
   - ~~Khi thông tin còn trong ngữ cảnh, CLAIMS trả lời ngang baseline.~~ *(Sửa 21/12 theo GĐ5: khi cả hai ngữ cảnh đều đủ, Full 0,771 so với B2 0,853, Δ −0,083, p 0,008 chưa hiệu chỉnh. Mất thông tin chiếm khoảng 2/3 khoảng cách, không phải toàn bộ.)*
   - Kể cả khi đoạn đúng không đứng đầu trong 5 đoạn B2 (66/400 câu test, R8, khám phá), Full vẫn thua B2 (−0,242, p 0,004): tóm tắt không kéo được thông tin từ đoạn hạng thấp lên.
   - **Vì sao khác bài báo** (bảng 5.1, ước lượng bằng độ phủ): kể cả khi ép ngân sách chung xuống 512 token, B2 bị cắt vẫn giữ thông tin đáp án tốt hơn tóm tắt CLAIMS, vì đoạn đúng thường đứng hạng 1. Điều kiện đánh giá của bài báo (nhiều tài liệu dài, nhiều nguồn, vượt cửa sổ) không có trong ViMedAQA. Đây là giải thích khả dĩ đã kiểm một phần, không phải chứng minh CLAIMS sẽ thắng trong điều kiện đó.
2. **Multi-hop:** CLAIMS gốc cũng không giúp. Trên 180 câu: B2 0,23, Full 0,19 (−4,4 điểm, không có ý nghĩa sau Holm); trên eval 120: B2-gd3 0,242, Full 0,183. Nút thắt là truy xuất một lượt bỏ sót bài thứ hai (B2 0,23 so với B2g 0,72), mà CLAIMS chỉ biến đổi đoạn đã truy xuất.
   - **Kể cả khi có đủ đoạn của cả hai bài** (Q13, khám phá): Fullg 0,372 so với B2g 0,722 (71/8 câu, p < 0,001). Tóm tắt nhiều tầng làm hỏng cả trường hợp đa tài liệu mà bài báo nhắm tới.
3. **Ours (B2+hop)** lấy thêm bài được nhắc tên trong văn bản đã truy xuất: +0,225 trên multi-hop, không hại câu một bước.
   - **Ablation P-hop cho thấy phát hiện cầu nối không cần lớp claim hay đồ thị** (2.1).
   - Thêm tóm tắt (B2+hop+S) không giúp thêm.
4. **Kết luận:**
   - Trong thiết lập ngữ cảnh ngắn, bằng chứng nằm gọn trong đoạn, cơ chế đồ thị cục bộ + tóm tắt nhiều tầng không cải thiện QA y khoa tiếng Việt.
   - Giá trị nằm ở việc tìm bằng chứng còn thiếu xuyên tài liệu.
   - Đồ thị có thể có ích khi cầu nối không xuất hiện nguyên văn (đồng tham chiếu, diễn đạt khác), nhưng tập multi-hop của nhóm không kiểm được điều này: chỉ 6/120 câu eval có thực thể ẩn không xuất hiện nguyên văn trong claim.
5. **Limitations:**
   - tập multi-hop dựng theo cầu nối nguyên văn (thiên lệch có lợi cho liên kết keyword);
   - lọc rò rỉ dựa trên chính bộ truy xuất của hệ thống;
   - judge là LLM (kèm số chấm tay của Q5);
   - dev dùng để chọn M, N; lưới M, N được mở rộng sau khi xem recall trên dev (ghi ở `giai_doan_3/README.md` 3.2); hướng B2+hop gợi ý từ phân tích trên cả 180 câu;
   - P-hop là ablation sau khóa;
   - vLLM không tất định theo lô.

Đây là kết quả âm cho cơ chế của đề tài nhưng **trung thực và có phân tích nguyên nhân**. Điều này đúng yêu cầu của giảng viên (không cần tái hiện đầy đủ, phải có phân tích định lượng và định tính).

## 5. Phương án đã cân nhắc và hủy

| Phương án | Vì sao hủy |
|---|---|
| **Bản 1: câu hỏi phụ cho bước 2** (Self-Ask, i-MedRAG) để chọn đoạn bước nhảy, cùng tập đánh giá mới (test-mới 400, multi-hop-mới khoảng 150 câu) | Cải tiến bước chọn đoạn của một phép mở rộng truy xuất **không phụ thuộc CLAIMS** (2.1), nên lệch đề tài. Cần dựng tập mới (sinh câu trong phiên Claude riêng, lọc rò rỉ, đóng băng) trong 19–22/12, chồng lên lịch viết báo cáo. Với khoảng 150 câu chỉ phát hiện được chênh lệch từ khoảng 10 điểm, trong khi mức tăng ước khoảng 6–9 điểm. |
| Liên kết cầu nối bằng embedding | Liên kết chỉ hỏng ở 2–6/60 câu dev. Tập không có cầu nối diễn đạt khác để đo giá trị. |
| Sắp ngữ cảnh thành chuỗi bằng chứng (KG²RAG) | Dev không có khoảng trống (Ours 0,763 ≈ B2g 0,737 khi có đoạn ẩn). |
| Full-qf (tóm tắt theo tầng có câu hỏi) | Tạm không chạy (Q10, luật mở lại ở 5.2). Bám đề tài nhất, nhưng phải chạy lại S4–S9. Tóm tắt không chứa được nhiều thông tin hơn 5 đoạn gốc; đường vượt B2 duy nhất là lọc nhiễu, khoảng trống chỉ khoảng 6 điểm. Ghi làm hướng tương lai. |
| HippoRAG 2, PropRAG, HopRAG; HyDE; top-k lớn hơn; cài lại RAPTOR hay SiReRAG | Đồ thị toàn kho rời chủ đề "cục bộ"; truy xuất một bước đã bão hòa; không đủ quota. |
| Dựng tập multi-hop mới "để claim có tác dụng" | Không có gì bảo đảm thắng. Tiêu chí chọn theo phương pháp là dựng tập để thắng. Nguồn youmed (bài ngắn, đoạn mang sẵn tiêu đề và keyword) có lẽ hiếm cầu nối mà claim giải được còn văn bản gốc thì không. Tốn 2–3 ngày đúng lúc viết báo cáo. |
| Ngân sách ngữ cảnh hẹp, mô phỏng điều kiện của bài báo (mục 5.1) | Kiểm trên val: B2 bị cắt vẫn giữ nhiều thông tin đáp án hơn tóm tắt CLAIMS ở mọi ngân sách. |

### 5.1 Kiểm khả thi: ngân sách ngữ cảnh hẹp (val 100, không tốn GPU, 18/12)

**Giả thuyết của nhóm** (bài báo không kiểm điều này): CLAIMS thắng trong bài báo một phần nhờ áp lực độ dài. Bài báo lấy 3 tài liệu từ mỗi nguồn (Simple Wikipedia, sách MedQA, StatPearls, PubMed; có full-text PMC thì lấy thêm), cắt thành đoạn ≤ 1.024 token (A.1), và baseline bị cắt theo độ dài tối đa của model (mục 4.3). Bài báo không nêu tổng độ dài ngữ cảnh mỗi câu, nên "vượt cửa sổ" là suy luận của nhóm. Câu hỏi: nếu đặt một ngân sách chung đủ chặt, CLAIMS có hơn B2 không?

**Cách ước.**
- Lấy ngữ cảnh thật đã đưa vào LLM (trường `context` trong `outputs/<cấu hình>_val.jsonl`) và cắt phần đầu theo ngân sách (khoảng 3,25 ký tự/token). Đoạn xếp theo hạng rerank, nên cắt phần đầu là giữ đoạn tốt nhất.
- Đo độ phủ đáp án bằng `scripts/analyze_loss.py::coverage`. Theo `giai_doan_3/README.md` mục 1.5, độ phủ dự đoán được tỉ lệ ĐÚNG.
- Chỉ dùng val (dev), không đụng test.

**Kết quả** (độ phủ đáp án trung bình; trong ngoặc là số câu bị cắt):

| Ngân sách | B2 | B2-10 | Full | Full-10 |
|---|---|---|---|---|
| 512 token | **0,882** (100) | **0,882** (100) | 0,718 (61) | 0,662 (76) |
| 768 token | **0,919** (93) | **0,919** (100) | 0,757 (26) | 0,734 (48) |
| 1.024 token | **0,936** (80) | **0,936** (100) | 0,764 (6) | 0,763 (26) |
| 1.536 token | **0,945** (33) | **0,948** (93) | 0,764 (0) | 0,771 (5) |
| Không cắt | 0,95 | – | 0,76 | – |

Độ dài ngữ cảnh thật (trung vị / max, ký tự): B2 4.529 / 6.319; B2-10 8.758 / 12.547; Full 1.984 / 4.633; Full-10 2.414 / 8.095.

**Đọc kết quả.**
- Kể cả ở 512 token, B2 chỉ còn khoảng 1–2 đoạn đầu (1.664 ký tự, đoạn trung bình khoảng 900 ký tự) mà vẫn phủ đáp án 0,88, trong khi tóm tắt CLAIMS **không bị cắt** chỉ phủ 0,76.
- Lý do: đoạn đúng (`src.retrieval.gold_chunk_ids`) trong 5 đoạn B2 của val đứng **hạng 1 ở 81/100 câu**, hạng 2 ở 9, hạng 3–4 ở 6, không có ở 4. Cắt đuôi gần như không mất gì, còn tóm tắt làm rơi chi tiết của chính đoạn đó.
- Điều kiện đánh giá của bài báo (nhiều nguồn, nhiều tài liệu dài) không có trong ViMedAQA, và ép ngân sách không tạo ra được điều kiện đó. Phép kiểm này **không** chứng minh CLAIMS thắng nhờ điều kiện đó; nó chỉ loại trường hợp "chỉ cần áp lực độ dài là CLAIMS thắng" trên dữ liệu này.
- **Quyết định: không chạy thiết lập ngân sách hẹp.** Đưa bảng này vào **Appendix** của báo cáo (yêu cầu giảng viên cho phép Appendix cho kết quả chi tiết), và một câu kèm số ở phần phân tích chính.
- **Hạn chế:**
  - Đây là **ước lượng**, không phải tỉ lệ ĐÚNG thật; báo cáo phải gọi đúng tên.
  - Độ phủ là độ đo từ vựng gần đúng, sàn nhiễu khoảng 0,6.
  - Độ phủ **thiên vị đoạn gốc**: đáp án mẫu gần như chép từ context (382/500 câu có ít nhất 80% âm tiết nằm trong context), còn tóm tắt diễn đạt lại. Đây cùng loại thiên lệch đã ghi cho ROUGE-L (`experiment_plan.md`, mục Đánh giá).
  - Chiều của kết quả được judge xác nhận ở mức không cắt (val: B2 0,81, Full 0,64; GĐ3 mục 1.5 cho thấy Full trả lời ngang B2 khi độ phủ ≥ 0,8). Ở các mức có cắt, tỉ lệ ĐÚNG chưa đo.
- Đoạn mã đo mới chạy tay; gom vào `scripts/analyze_loss.py` (việc R7) để tái lập.

### 5.2 Luật nếu mở lại Full-qf (Q10)

1. Sửa **chỉ** Prompt 5 (`layer_prompt`): thêm câu hỏi và dặn giữ thông tin liên quan tới câu hỏi. Mọi bước khác giữ như Full.
2. Viết prompt trước khi xem kết quả. Chạy val 100 chỉ để sửa lỗi định dạng; không chỉnh nội dung theo điểm val.
3. Ghi vào `experiment_plan.md` trước khi chạy test: commit hash, và hai phép so đặt trước (Holm trong nhóm 2): **Full → Full-qf** và **B2 → H-qf**. Kèm độ phủ theo tầng (`analyze_loss.py`).
4. Chạy test 400 đúng một lần, cùng lượt với một lần sinh lại Full để cùng lô vLLM. Báo mọi kết quả.
5. Hợp lệ dù test 400 đã dùng: Full-qf không được chọn hay chỉnh dựa trên test. Test chỉ đóng vai trò đánh giá.

## 6. Việc cần làm

| Mã | Việc | Người | GPU | Hạn |
|---|---|---|---|---|
| R1 | Q5: tạo sheet chấm tay mù, đưa lên `cham_tay/`, giao Nhật | Tuấn | Không | 19/12 |
| R2 | Q2: thêm vào `scripts/analyze_hop_eval.py` bảng 2.1 đủ ba cột (claim, đoạn gốc, tên nút đồ thị) cho dev và eval, cùng phần chẩn đoán 2.2 cho dev; thêm hàm nhỏ trong `src/hop.py` để dùng đoạn B2 và tên nút làm đầu vào liên kết (không sửa `link_docs`), kèm test | Tuấn | Không | 19/12 |
| R3 | Ghi chú sửa câu chữ vào `giai_doan_3/README.md` (mục 2 điểm 3, mục 3, mục 9) và `experiment_plan.md` (mục Chốt GĐ3, thêm điểm 8: ablation quy công và bảng 5.1) | Tuấn | Không | 19/12 |
| R4 | T9 ví dụ định tính, gồm ví dụ của Q6 | Tuấn | Không | 20/12 |
| R5 | (Tùy chọn, Q3) P-hop mức câu trả lời. Cần: cờ nguồn liên kết (claim/đoạn) trong `scripts/run_hop.py`; notebook 06 chấm reranker cho ứng viên P-hop; notebook 07 sinh P-hop và Ours **cùng lượt** trên dev 60 + eval 120; judge khoảng 36 lượt (360 câu trả lời, lô 10). Số Ours chính thức vẫn là số đã khóa; Ours sinh lại chỉ làm cặp so với P-hop. | Tuấn | Kaggle, dưới 1 giờ | 21/12, bỏ nếu trễ |
| R6 | Báo cáo theo mục 4 và mục 7.3 | Điền viết, Tuấn duyệt | – | 24–30/12 |
| R7 | Gom đo ngân sách hẹp (5.1) vào `scripts/analyze_loss.py` (cờ `--budget`, chỉ val), kèm test cho hàm cắt ngữ cảnh | Tuấn | Không | 19/12 |
| R8 | Q14: Full so với B2 trên test 400 theo hạng đoạn đúng, McNemar trong từng nhóm; gom vào script, kèm test | Tuấn | Không | 20/12 |

**Trạng thái 18/12 khuya:** R1, R2, R3, R4, R7, R8 xong (R1 gồm cả kết quả chấm tay).
- R8 (Q14, khám phá sau khóa): Hạng đoạn đúng trong 5 đoạn B2 (test 400): hạng 1 313 câu, hạng 2–5 66, không có 21. B2 → Full: hạng 1 Δ −0,204 (82/18, p < 0,0001); **hạng 2–5 Δ −0,242 (22/6, p 0,004)**; không có Δ +0,095 (0/2, p 0,50). Tập sạch cùng chiều (hạng 2–5: −0,213, p 0,03). B2 → H: hạng 1 +0,006, hạng 2–5 −0,136 (p 0,08). **Giả thuyết bị bác:** khi đoạn đúng không đứng đầu, tóm tắt không kéo được thông tin lên mà còn thua nhiều hơn; chỉ nhóm không có đoạn đúng (21 câu) Full nhỉnh hơn 2 câu, quá ít để kết luận. Tái lập `python -m scripts.analyze_gold_rank`, bản in `outputs/phan_tich/analyze_gold_rank_1812.txt`.
- R4: `docs/giai_doan_3/vi_du.md`, 5 nhóm ví dụ chọn theo luật cố định (seed 42) bằng `python -m scripts.vi_du_dinh_tinh`, gồm ví dụ Q6 (mhf_068). Phát hiện khi đọc: (a) mhf_009 bị judge chấm B2g ĐÚNG dù câu trả lời không nêu "mất ngủ" (lỗi judge, đưa vào phân tích R1); (b) mhf_017 cho thấy tóm tắt có thể giữ chữ mà mất liên kết thuốc–tác dụng phụ, kiểu mất mà độ phủ từ vựng không đo được.
- R1: sheet chấm tay mù bản chính trên Drive `cham_tay/` (vị trí và ID: `docs/vi_tri_output.md`), kèm Doc hướng dẫn trích nguyên văn tiêu chí judge-v2. `key.json` chỉ ở máy Tuấn, lưu thêm `thuc_the`, `noi_dung` của judge để tính đồng ý từng trường multi-hop. Nhật chấm xong 18/12 khuya. Một bước: đồng ý ĐÚNG/không 0,942 (kappa 0,826); multi-hop 0,800 (kappa 0,538); judge dễ hơn người 2,5 và 3,3 điểm tỉ lệ ĐÚNG. Chi tiết `docs/judge.md`, mục "Kết quả R1".
- R2: `src/hop.py` thêm `passages_as_claims`, `link_docs_by_nodes` (không sửa `link_docs`); `scripts/analyze_hop_eval.py` in bảng 2.1 và chẩn đoán 2.2. Số in ra khớp từng ô bảng 2.1 và 2.2.
- R7: `python -m scripts.analyze_loss --budget`. Số khớp bảng 5.1; thêm hai ô đang để "–": không cắt B2-10 0,962, Full-10 0,771.
- R3: ghi chú "Sửa 18/12" ở `giai_doan_3/README.md` (mục 2, 3, 9), điểm 8 trong `experiment_plan.md` (Chốt GĐ3).

## 7. Đánh giá lại lựa chọn dữ liệu

### 7.1 Lựa chọn ViMedAQA là đánh đổi đã biết, không phải sai sót

- **Đã thấy trước từ 08/12** (`experiment_plan.md`, đầu file): đoạn văn gốc của 85% câu test nằm trọn trong một đoạn, trong khi thế mạnh của CLAIMS là gom thông tin từ nhiều nguồn. Vì vậy nhóm chốt câu chuyện **"CLAIMS giúp khi nào?"** (08/12), không đặt mục tiêu "CLAIMS tốt hơn", và dựng thêm tập multi-hop (RQ2, chốt 09/12).
- **Lý do vẫn chọn:**
  - giảng viên cộng điểm cho dữ liệu tiếng Việt;
  - ViMedAQA có kèm kho tài liệu và biết bài gốc, nên đo được Recall và độ phủ đáp án qua từng bước. Mọi phân tích mất thông tin (GĐ3 mục 1) đều dựa vào điều này;
  - tài liệu của nhóm không ghi việc đã xét bộ dữ liệu nào khác. Tìm lại ngày 18/12 không thấy bộ QA y khoa **lâm sàng** tiếng Việt nào có kho kèm theo mà câu hỏi cần nhiều tài liệu. ViHealthQA (Nguyen et al., 2022) theo mô tả là cặp câu hỏi–đoạn trả lời, tức cũng một đoạn.
  - **Bổ sung 18/12:** tìm thấy ViHERMES (arXiv:2602.07361), một benchmark QA multi-hop dựa trên đồ thị cho **quy định y tế** Việt Nam (không phải y khoa lâm sàng). Chưa đánh giá license, kho, kích thước. Không chuyển sang vì quá muộn và lệch miền lâm sàng của đề tài đã chọn; nêu trong báo cáo như hướng tương lai (dữ liệu có cấu trúc nhiều bước thật).
- **Yêu cầu của giảng viên** (`LM-code_requirements.md`): được đổi dữ liệu nếu giải thích được lý do; không cần tái hiện đầy đủ; bắt buộc có baseline, phân tích định lượng và định tính. Kết quả âm có nguyên nhân đo được đáp ứng đủ.
- **Rút kinh nghiệm (nội bộ, không đưa vào báo cáo):** phép kiểm ngân sách hẹp (5.1) không tốn GPU. Phần của B2 (hạng đoạn đúng, độ phủ khi cắt) đã làm được khi có B2 trên val (GĐ1, khoảng 13/12); phần so với tóm tắt làm được từ lượt chạy thử 20 câu ngày 17/12, trước khi chạy val 100 và test 400. Biết sớm thì hướng đi có lẽ vẫn vậy (đề tài cố định, không có dữ liệu tiếng Việt lâm sàng phù hợp hơn), nhưng nhóm định hướng phân tích sớm hơn được.

### 7.2 Bài báo gốc đánh giá thế nào, và vì sao không bắt chước được

Theo bài báo (mục 4.1–4.2, A.1, A.5, H):
- **Không có tập multi-hop.** Dùng benchmark trắc nghiệm có sẵn: PubMedQA, MedQA, 6 môn y sinh của MMLU.
- **Ngữ cảnh nhiều nguồn:** 3 tài liệu từ mỗi nguồn (Simple Wikipedia, sách MedQA, StatPearls, PubMed abstract; bài có full-text PMC thì lấy thêm full-text), mọi đầu vào cắt thành đoạn ≤ 1.024 token "để không vượt cửa sổ ngữ cảnh của model" (A.1). Không nêu tổng độ dài mỗi câu. Trong lúc tóm tắt theo tầng, khi tổng các bản tóm tắt con vượt 2k token thì nén bằng KMeans (A.5). Baseline RAG "bị cắt theo độ dài tối đa của model" (mục 4.3); baseline ablation Rewrite và HyDE thêm đoạn "cho tới giới hạn ngữ cảnh" (phụ lục H).
- **Lý lẽ "đa tài liệu"** dựa trên đo đạc thành phần (cộng đồng theo đồ thị thắng cộng đồng theo ngữ nghĩa 59,35%; độ đa dạng nguồn 0,96) và ví dụ minh họa. Không đo trên câu thật sự cần nhiều bước.
- Phụ lục C: cấu trúc đồ thị dự đoán đúng/sai kém; nội dung tóm tắt (điểm reranker) dự đoán tốt hơn.

Muốn bắt chước thì phải đổi sang câu trắc nghiệm tiếng Anh và kho nhiều nguồn: mất điểm cộng tiếng Việt, tốn quota hơn nhiều, và chỉ còn là tái hiện. Phần ép ngân sách đã kiểm (5.1) và không tái tạo được điều kiện đó trên ViMedAQA.

### 7.3 Cách trình bày trong báo cáo

- Lựa chọn dữ liệu là **một phát hiện**, không phải lỗi. Câu gợi ý: *"Giá trị của RAG dựa trên tóm tắt phụ thuộc vào chế độ dữ liệu: khi bằng chứng nằm gọn trong một đoạn và ngữ cảnh vừa cửa sổ, tóm tắt chỉ có thể làm mất thông tin."* Kèm bảng 5.1 và độ phủ theo tầng.
- Nêu rõ điều kiện đánh giá khác bài báo (bảng "Định vị so với bài báo" trong `experiment_plan.md`) để người đọc không so trực tiếp các con số.
- Không viết rằng CLAIMS "sai" hay "kém nói chung". Chỉ kết luận trong phạm vi thiết lập đã đo.

## 8. Tài liệu liên quan cần trích dẫn trong báo cáo (thảo luận, không cài)

- **Mở rộng truy xuất theo đồ thị:** KG²RAG (Zhu et al., NAACL 2025); HippoRAG 2 (Gutiérrez et al., 2025, arXiv:2502.14802).
- **Truy xuất nhiều bước:** IRCoT (Trivedi et al., ACL 2023); Self-Ask (Press et al., Findings of EMNLP 2023); i-MedRAG (Xiong et al., PSB 2025).
- **Mất thông tin khi nén ngữ cảnh:** RECOMP (Xu et al., ICLR 2024).
- **Shortcut trong tập multi-hop:** MuSiQue (Trivedi et al., TACL 2022).
- **Nút thắt suy luận trong Graph-RAG:** Zarinkia et al., 2026, arXiv:2603.14045.

Mới đọc abstract và tóm tắt; kiểm chi tiết trước khi trích dẫn.
