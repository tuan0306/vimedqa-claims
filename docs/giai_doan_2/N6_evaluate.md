# N6: độ đo tự động `src/evaluate.py` (Nhật)

**Chuyển sang GĐ2 ngày 14/12.** N6 trước thuộc bước 6 của GĐ1 (`plan_giai_doan_1.md`). `evaluate.py` đọc đầu ra **cùng một định dạng** cho mọi cấu hình (baseline và CLAIMS), nên làm xong là dùng được ngay cho baseline đã có, không phải chờ CLAIMS.

Đầu vào chung: `outputs/<cấu hình>_<split>.jsonl`, mỗi dòng có `question_idx`, `topic`, `question`, `reference`, `config`, `chunk_ids`, `context`, `prediction` (`scripts/run_baseline.py`). Câu multi-hop lấy thêm `hidden_entity` từ `src/data.py::load_multihop`.

---

## N6: `src/evaluate.py` (độ đo tự động)

**Hạn:** PR 17/12. **Nhánh:** `n6-evaluate`. **Người duyệt:** Tuấn.

Giữ **đúng giao diện** ở `phan_cong.md`, mục "Giao diện `evaluate.py`": `rouge_l`, `bertscore_f1`, `bleu`, `bootstrap_ci`, `mcnemar`, `cohen_kappa`. Yêu cầu và tiêu chí đạt không đổi:
- Tokenizer âm tiết, chữ thường, giữ dấu, **dùng chung** cho ROUGE-L và BLEU. Có thể dùng lại `src/retrieval.py::tokenize` (tách `\w+`, chữ thường) để mọi chỗ trong dự án tách giống nhau.
- Test câu tiếng Việt có dấu: ROUGE không về 0 (tokenizer mặc định của `rouge-score` xóa ký tự ngoài a–z0–9).
- Test `mcnemar` (bản exact, nhị thức) và `cohen_kappa` trên ví dụ tính tay. `bertscore_f1` test bằng `pytest.importorskip("bert_score")`.
- Được thêm `scipy` vào `requirements.txt` (Phong cũng thêm ở P10; ai merge sau thì giải xung đột).

Không làm: Recall@k, MRR (đã có ở `src/retrieval.py`), LLM-judge (Tuấn, `judge_runner.md`), bảng tổng hợp (GĐ3).

## Chấm tay N2 (cặp với Phong, P4)

**Hạn:** 17/12. Chấm 20 câu trả lời baseline trên val theo **đúng tiêu chí** ở `docs/judge.md`. Tuấn gửi Sheet và danh sách 20 câu (không ghi tên cấu hình). Chấm độc lập theo `quy_trinh.md` mục 5. Mục đích đã đổi: không còn để chọn model chấm (đã chốt Gemini 3.5 Flash-Lite), mà để đo độ đồng ý giữa người và judge, và chọn cỡ lô (Tuấn chạy judge trên chính 20 câu này).
