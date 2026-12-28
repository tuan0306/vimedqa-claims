# vimedqa-claims

Hỏi đáp y khoa tiếng Việt bằng CLAIMS: đồ thị tri thức cục bộ + tóm tắt theo tầng. Đồ án cuối kỳ NLP (LM03).

- **Demo:** `demo.ipynb` (chạy trên Kaggle T4 x2 hoặc Colab T4, bấm Run All; sinh bởi `scripts/make_notebook_demo.py`)
- Kế hoạch: `docs/experiment_plan.md`, `docs/plan_giai_doan_1.md`
- Tiến độ và kết quả mới nhất: `docs/giai_doan_6/README.md`; dàn ý báo cáo: `docs/giai_doan_7/README.md`; vị trí output: `docs/vi_tri_output.md`
- Phân công: `docs/phan_cong.md`
- Quy trình làm việc (cài đặt, git, Pull Request): `docs/quy_trinh.md`

## Cài đặt

```bash
uv venv .venv
.venv\Scripts\activate          # Windows; Linux/macOS: source .venv/bin/activate
uv pip install -r requirements.txt
pytest
```
