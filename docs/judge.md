# Tiêu chí chấm ĐÚNG / MỘT PHẦN / SAI và prompt judge (bản chính, chốt 14/12/2026)

Văn bản prompt chính xác nằm ở `src/prompts.py` (`judge_prompt`, `multihop_label`, phiên bản `JUDGE_VERSION = "judge-v2"`, đổi từ v1 ngày 16/12, xem mục "Lượt thử 16/12"). File này giải thích tiêu chí, lý do và cách vận hành. Người chấm tay dùng **đúng tiêu chí này**. Đổi bất kỳ chữ nào trong prompt thì phải tăng `JUDGE_VERSION` và chấm lại.

**Không đổi tiêu chí sau khi thấy kết quả CLAIMS.** Tiêu chí được chốt trước khi có đầu ra của A1, A2, Full, H.

## Model chấm

Gemini 3.5 Flash-Lite. Lý do chọn và hạn mức: `experiment_plan.md`, mục Đánh giá. Khác họ với Qwen (model trả lời) và khác Claude Opus 5.5 (model sinh câu multi-hop). Judge chỉ thấy câu hỏi, đáp án mẫu và câu trả lời, **không thấy ngữ cảnh truy xuất**, không biết tên cấu hình.

## Nguyên tắc

1. **Đáp án mẫu là chuẩn.** Judge không dùng hiểu biết riêng để chấm đúng một câu trả lời khác đáp án mẫu. Lý do: 106/500 câu val/test có lỗi dữ liệu (đáp án không có trong context, trả lời ý khác, câu hỏi mơ hồ). Nhóm xử lý việc này bằng cách báo mọi bảng trên cả tập đủ và tập sạch (`experiment_plan.md`, mục Lỗi dữ liệu). Nếu judge tự sửa đáp án mẫu thì hai tập không còn so được. Ví dụ `medicine_262`: hỏi củ Bách bộ "dùng khi nào là tốt nhất", đáp án mẫu nói về tuổi củ, câu trả lời nói về mùa thu hoạch, nên chấm SAI. Câu này **không** bị gắn cờ lỗi, nên vẫn nằm trong tập sạch. Đây là giới hạn đã chấp nhận khi lấy đáp án mẫu làm chuẩn: một số câu hỏi mơ hồ lọt qua lượt kiểm tra dữ liệu sẽ kéo điểm tuyệt đối xuống, nhưng mọi cấu hình bị chấm theo cùng một đáp án mẫu.
2. **Ý chính** là thông tin trực tiếp trả lời câu hỏi (tên chất, tên bệnh, nguyên nhân, cách xử trí, thời điểm, con số). Lời giải thích thêm và ví dụ trong đáp án mẫu không phải ý chính. Đọc hết câu trả lời: ý chính đúng nằm ở câu nào cũng được tính, kể cả khi câu đầu nói ý khác. Đáp án mẫu ViMedAQA thường lặp lại câu hỏi rồi mới trả lời (trung vị 97 ký tự), nên phần lặp lại không tính.
3. **Chấp nhận diễn đạt khác, từ đồng nghĩa, tên tương đương**, và cách nói cụ thể hơn nhưng phù hợp. Ví dụ thật trên val:
   - `body-part_2827`: "không có enzym cellulase" tương đương "thiếu enzyme phân tách liên kết beta-glucose".
   - `body-part_2299`: đáp án mẫu "gây các vấn đề về xoang", câu trả lời "đau đầu, nghẹt mũi, viêm xoang", là cụ thể hơn nhưng phù hợp.
4. **Không xét độ dài, văn phong, chính tả.** Thông tin thêm không bị trừ, kể cả khi người chấm cho là nó sai về y khoa; chỉ trừ khi mâu thuẫn trực tiếp với đáp án mẫu. Lý do: tóm tắt của CLAIMS diễn đạt lại, không được thiệt so với cấu hình chép đoạn gốc. ROUGE-L đã thiên vị phía chép lại (`experiment_plan.md`).
5. **Câu hỏi hỏi một danh sách:** đếm số mục n của đáp án mẫu và số mục k của câu trả lời khớp với chúng. ĐÚNG nếu k ≥ n/2 (n = 5 thì cần k ≥ 3), MỘT PHẦN nếu 1 ≤ k < n/2, SAI nếu k = 0. Mục thêm không có trong đáp án mẫu không bị trừ và không được đếm vào k. Judge ghi k/n trong `ly_do`. Lý do: prompt trả lời giới hạn 1–3 câu (`_ANSWER_RULES`), còn nhiều đáp án mẫu là danh sách dài, nhất là ở multi-hop (ví dụ `mhf_029` liệt kê 7 trường hợp cần đi khám).
6. **Câu hỏi hỏi một đối tượng cụ thể** mà câu trả lời nêu đối tượng đúng kèm đối tượng khác như cũng là đáp án: MỘT PHẦN. Ví dụ thật `drug_121` (B2): hỏi thành phần nào gây huyết khối, đáp án mẫu "vitamin C", câu trả lời "sorbitol và vitamin C". Khác với nguyên tắc 5: ở đây câu hỏi chỉ có một đáp án, nêu thêm là trả lời lấp lửng.
7. **Chấm từng mục độc lập.** Một lô không có hai câu trả lời cho cùng một câu hỏi (`judge_prompt` kiểm tra), để judge không so các cấu hình với nhau.

## Ba nhãn (câu một bước: val, test)

| Nhãn | Định nghĩa |
|---|---|
| **ĐÚNG** (`DUNG`) | Có đủ ý chính của đáp án mẫu (danh sách: theo nguyên tắc 5) và không có thông tin mâu thuẫn với đáp án mẫu. |
| **MỘT PHẦN** (`MOT_PHAN`) | Có ít nhất một ý chính đúng nhưng thiếu ý chính khác; hoặc ý chính đúng nhưng ở chính phần được hỏi có thông tin mâu thuẫn với đáp án mẫu (gồm nguyên tắc 6). |
| **SAI** (`SAI`) | Không có ý chính nào đúng; mâu thuẫn với đáp án mẫu; trả lời ý khác; chỉ nói chung chung; hoặc nói không có thông tin, không trả lời được. |

Câu trả lời rỗng được tính SAI mà không gọi judge.

## Câu multi-hop: hai trường, nhãn do code tính

Câu multi-hop có hai bước: xác định thực thể ẩn, rồi hỏi một thông tin về nó. Đáp án mẫu mở đầu bằng "Đó là <thực thể ẩn>". Judge nhận thêm `hidden_entity` và trả hai trường thay cho một nhãn:

- `thuc_the`: `DUNG` (nêu đúng thực thể ẩn, chấp nhận tên đồng nghĩa); `SAI` (coi một thực thể khác là đối tượng được hỏi, **kể cả thực thể đã có trong câu hỏi**); `KHONG_NEU` (không nói rõ, hoặc nêu nhiều khả năng mà không chọn).
- `noi_dung`: chấm riêng phần thông tin được hỏi theo ba nhãn ở trên.

Nhãn cuối do `multihop_label` tính:

| `thuc_the` \ `noi_dung` | DUNG | MOT_PHAN | SAI |
|---|---|---|---|
| **DUNG** | ĐÚNG | MỘT PHẦN | MỘT PHẦN |
| **KHONG_NEU** | ĐÚNG | MỘT PHẦN | SAI |
| **SAI** | SAI | SAI | SAI |

Lý do thiết kế:
- Chia nhỏ quyết định giúp judge nhỏ chấm ổn định hơn một nhãn tổng hợp. Bảng ánh xạ cố định nên không để judge tự cân hai bước.
- Ba kiểu sai trong lượt oracle 180 câu (`multihop_generation.md`) tách ra được: không xác định được thực thể (`mhf_092`, `mhf_142`: "tài liệu không đề cập", ra KHONG_NEU), nhận nhầm thực thể đã nêu trong câu hỏi (`mhf_054`, `mhf_038`: ra SAI), và đúng thực thể nhưng sai phần sau (`mhf_042`: ra MỘT PHẦN).
- `KHONG_NEU` cộng nội dung đúng vẫn được ĐÚNG: có câu chỉ hỏi phần sau, không đòi gọi tên (`mhf_109` hỏi dấu hiệu khám mắt; trả lời "phù gai thị" mà không gọi tên "giả u não" vẫn là trả lời đúng điều được hỏi).
- Đúng thực thể nhưng nội dung sai được MỘT PHẦN, vì đã làm đúng một trong hai bước.
- Tỉ lệ `thuc_the = DUNG` theo cấu hình là số đo riêng cho RQ2: cấu hình có giúp tìm ra bài thứ hai không.

## Số báo cáo

Giữ quy tắc chốt 09/12: số chính là tỉ lệ ĐÚNG (MỘT PHẦN tính 0), dùng cho McNemar. Số phụ là điểm mềm (ĐÚNG 1, MỘT PHẦN 0,5, SAI 0), dùng cho bootstrap CI. Mọi bảng val/test báo trên cả tập đủ và tập sạch. Riêng multi-hop báo thêm tỉ lệ `thuc_the = DUNG`.

## Vận hành (cho `evaluate.py`)

- **Đầu vào mỗi lô:** câu hỏi, đáp án mẫu, câu trả lời (multi-hop thêm `hidden_entity`). id trong prompt là số thứ tự 1..n, không lộ `question_idx` hay cấu hình. Câu một bước và câu multi-hop chấm ở lô riêng (hai dạng prompt).
- **Xếp lô:** trộn ngẫu nhiên mọi câu trả lời của mọi cấu hình (seed 42), rồi chia lô sao cho không lô nào có hai câu trả lời cho cùng một câu hỏi.
- **Đầu ra:** mảng JSON, mỗi mục `id`, `ly_do` (tối đa 20 từ), rồi `nhan` (câu một bước) hoặc `thuc_the`, `noi_dung` (multi-hop). `ly_do` đứng trước để judge nêu lý do rồi mới cho nhãn. Nhiệt độ 0.
- **Kiểm tra đầu ra:** đủ id 1..n, mỗi id một lần, giá trị nằm trong `JUDGE_LABELS` / `ENTITY_VALUES`. Sai định dạng thì gọi lại cả lô một lần; vẫn sai thì chấm từng câu riêng. Mỗi lần gọi lại đều tính vào hạn mức ngày.
- **Cache** theo (`question_idx`, băm của câu trả lời, `JUDGE_VERSION`), **không theo cấu hình**. Hai cấu hình cho cùng một câu trả lời chỉ chấm một lần. Cấu hình R (chọn giữa đầu ra B2 và CLAIMS) không tốn thêm lời gọi. Mỗi lần chấm lưu cả `ly_do` để làm phân tích lỗi.
- **Cỡ lô:** đề xuất 10, chốt bằng lượt chấm tay (P4/N2). Chấm cùng các câu đó ở cỡ lô 1 và cỡ lô 10. Nếu mức đồng ý với người ở cỡ 10 không thấp hơn rõ rệt thì giữ 10.
- **Độ dài:** lô 10 câu multi-hop khoảng 10.300 ký tự, lô 10 câu val khoảng 6.300 ký tự (đo trên đầu ra B2 thật, 14/12). Còn rất xa hạn mức 250k token mỗi phút.

## Chấm tay (P4/N2)

Người chấm dùng đúng các nguyên tắc và bảng ở trên. Sheet có các cột `question_idx`, nhãn (multi-hop: `thuc_the`, `noi_dung`), lý do một câu. Người chấm không thấy tên cấu hình và không thấy nhãn của judge. Báo tỉ lệ đồng ý và kappa giữa người và judge.

**Kết quả R1 (18/12 khuya, Nhật chấm, `python -m scripts.analyze_human_check`, bản in `outputs/phan_tich/analyze_human_check_1812.txt`):**
- Một bước 120 câu: đồng ý 3 nhãn 0,917 (kappa 0,765); ĐÚNG/không 0,942 (kappa 0,826). Tỉ lệ ĐÚNG người 0,775, judge 0,800: judge dễ hơn người khoảng 2,5 điểm. 7 câu lệch ĐÚNG/không, 6 câu judge ĐÚNG mà người MỘT PHẦN (ranh giới ĐÚNG/MỘT PHẦN, như đã ghi ở mục "judge-v2"), 1 câu ngược lại (d056, B2).
- Multi-hop 60 câu: đồng ý 3 nhãn 0,700 (kappa 0,550); ĐÚNG/không 0,800 (kappa 0,538). Tỉ lệ ĐÚNG người 0,300, judge 0,333. Từng trường: `thuc_the` 0,817 (kappa 0,648), `noi_dung` 0,633 (kappa 0,445). Lệch chủ yếu ở ranh giới ĐÚNG/MỘT PHẦN của nội dung (danh sách nhiều mục, quy tắc n/2), chia hai chiều (7 câu judge dễ hơn, 5 câu khó hơn).
- Mức lệch tổng (2,5 và 3,3 điểm) nhỏ hơn nhiều các chênh lệch chính (B2 → Full −19,5 điểm, B2g → Fullg −35 điểm). Mỗi cấu hình chỉ có 2–4 câu trong mẫu, nên không đo được judge có thiên lệch theo cấu hình hay không; ghi vào hạn chế. Hai câu Fullg trong mẫu judge chấm ĐÚNG mà người chấm MỘT PHẦN, tức nếu có thiên lệch thì judge đang có lợi cho Fullg, không làm khoảng cách B2g–Fullg to ra.

## Chưa kiểm tra

- Ngưỡng k ≥ n/2 ở nguyên tắc 5 là quy ước của nhóm, chưa đối chiếu với chấm tay.
- Các ví dụ trong prompt là ví dụ tự đặt (không lấy từ dữ liệu chấm) để tránh rò rỉ. Ví dụ về thuốc và vitamin chỉ để minh họa cách chấm.

## Lượt thử 16/12 (Tuấn)

Model: `gemini-3.5-flash-lite` (tên đúng như API nhận, Google AI Studio, gói miễn phí). Chấm B2_val và B0_val (200 câu trả lời, cỡ lô 10, `scripts/run_judge.py`, cache riêng `outputs/judge_smoke.sqlite`, không dùng cho số báo cáo).
- Định dạng: 40/40 lô trả JSON đúng ngay lần đầu, không lô nào phải gọi lại vì sai định dạng.
- Hạn mức: khoảng 1/3 lần gọi bị 503 (model quá tải), script chờ 30 giây rồi gọi lại. Mỗi lần 503 tính vào `--max-calls`, nên ngày chấm baseline cần dư lượt gọi.
- judge-v1 sai có hệ thống ở hai chỗ (đọc tay 200 câu): (a) quá dễ ở câu hỏi danh sách, ghi "nêu được một nửa" khi chỉ khớp 1/5, 1/6, 1/9 mục, có câu không khớp mục nào (`disease_10329`, `medicine_5099`, `medicine_9535`, `disease_10070` của B0); (b) quá chặt khi ý đúng nằm sau câu đầu (`drug_7063`, B2) hoặc khi câu trả lời có mục thêm mà judge cho là sai y khoa (`body-part_1669`, B2). judge-v2 viết rõ nguyên tắc 2, 4, 5 (ở trên) và thêm một ví dụ câu danh sách; tiêu chí không đổi.
- judge-v2 trên cùng 200 câu: sửa được 7/8 lỗi đã thấy. Còn khoảng 5 câu đáng bàn, chủ yếu câu ranh giới ĐÚNG/MỘT PHẦN (`body-part_597` khớp 2/3 mục mà chấm MỘT PHẦN, `disease_11686` "qua máu, bạch huyết" mà chấm SAI so với "di căn"). Không chỉnh tiếp trên cùng 200 câu này để tránh khớp prompt theo dữ liệu thử; mức đồng ý thật đo bằng P4/N2.
- Tỉ lệ ĐÚNG (v2): B2 85/100, B0 29/100.
