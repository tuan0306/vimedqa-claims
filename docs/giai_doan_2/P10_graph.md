# P10: module đồ thị `src/claims/graph.py` (Phong)

**Hạn:** PR 17/12 (mở Draft PR ngay 15/12). Tuấn ghép code từ nhánh Draft để chạy mốc 17/12, nên **giữ đúng tên hàm trong đặc tả ngay từ commit đầu** và đẩy code lên nhánh mỗi tối. **Nhánh:** `p10-graph`. **Người duyệt:** Tuấn.

**Phạm vi:** toàn bộ phần CPU của CLAIMS từ lúc đã có claim, triple, vector và điểm reranker, đến lúc biết phải tóm tắt claim nào theo thứ tự nào. **Không gọi LLM, không nạp model.** Vector và điểm được truyền vào dưới dạng `numpy` / `dict`, nên mọi hàm chạy và test được ở local.

Đọc trước: bài báo `docs/2026.acl-long.743.md` mục 3.2, 3.3 và phụ lục A.4; `docs/giai_doan_2/README.md` (các bước S4, S7).

## Khái niệm

- **Claim:** một câu đã tách từ đoạn. Mỗi claim có **đúng một triple** (`subject`, `predicate`, `object`).
- **Nút:** một cụm thực thể (subject hoặc object) sau khi gộp bằng UPGMA.
- **Cạnh:** mỗi claim là **một cạnh** nối nút của subject với nút của object. Cạnh vô hướng, cho phép nhiều cạnh giữa hai nút. Subject và object cùng cụm thì cạnh là vòng tự thân (giữ lại).
- **Láng giềng 1-hop của một claim:** mọi claim khác có chung ít nhất một đầu mút (nút) với nó.

## Giao diện (giữ đúng tên và kiểu để code của Tuấn gọi được)

```python
def normalize_claim(text: str) -> str
    # NFC, chữ thường, gộp mọi khoảng trắng thành một, bỏ khoảng trắng và dấu chấm ở hai đầu.

def merge_duplicate_claims(texts: list[str], emb: np.ndarray, threshold: float = 0.95) -> list[int]
    # Gộp claim trùng trong MỘT câu hỏi. Hai claim cùng nhóm nếu normalize_claim giống nhau
    # HOẶC cosine(emb) > threshold. Gộp bắc cầu (union-find). Trả về mã nhóm cho từng claim,
    # đánh số 0, 1, 2… theo lần xuất hiện đầu tiên. emb đã chuẩn hóa L2 (bge-m3 normalize_embeddings=True).

def is_numeric_entity(name: str) -> bool
    # True nếu hơn 50% số ký tự không phải khoảng trắng là chữ số (phụ lục A.4).

def cluster_entities(names: list[str], emb: np.ndarray, threshold: float = 0.8) -> list[int]
    # UPGMA (scipy.cluster.hierarchy.linkage, method="average", metric="cosine") rồi
    # fcluster(criterion="distance", t=1 - threshold). Thực thể số (is_numeric_entity) luôn là
    # cụm riêng, không đưa vào clustering. Tên giống hệt sau normalize_claim luôn cùng cụm
    # (kể cả thực thể số: "500" và "500" là một thực thể; luật số chỉ cấm gộp hai tên số KHÁC nhau).
    # Trả về mã cụm cho từng tên, đánh số 0, 1, 2… theo lần xuất hiện đầu tiên (ổn định giữa các lần chạy).
    # 0 hoặc 1 tên (sau khi bỏ thực thể số): không gọi linkage.

def build_graph(claims: list[dict], entity_cluster: dict[str, int]) -> dict
    # claims: mỗi dict có claim_id, text, sources (list chunk_id), subject, predicate, object, score.
    # entity_cluster: tên thực thể -> mã cụm (từ cluster_entities).
    # Trả về {"nodes": [...], "edges": [...]} theo định dạng ở mục "File đồ thị".
    # Tên đại diện của nút: tên xuất hiện nhiều nhất trong cụm, hòa thì tên xuất hiện trước.

def claim_neighbors(graph: dict) -> dict[str, set[str]]
    # claim_id -> tập claim_id láng giềng 1-hop (không gồm chính nó).

def top_claims(scores: dict[str, float], k: int = 10) -> list[str]
    # k claim điểm reranker cao nhất; hòa điểm theo claim_id tăng dần.

def select_claims_of_interest(ranked: list[str], neighbors: dict[str, set[str]]) -> list[str]
    # ranked: ứng viên đã xếp theo điểm tóm tắt thử giảm dần (bước S6).
    # Duyệt từ trên xuống, giữ claim nếu nó KHÔNG là láng giềng 1-hop của claim đã giữ trước đó.
    # (Bài báo: "remove all claims that are 1-hop neighbors of higher ranked claims"; nhóm hiểu là
    # so với claim đã GIỮ, kiểu non-maximum suppression. Ghi cách hiểu này vào báo cáo.)

def summary_plan(neighbors: dict[str, set[str]], start: str) -> list[list[tuple[str, list[str]]]]
    # Kế hoạch tóm tắt theo tầng cho một claim of interest.
    # Tầng i = các claim cách start đúng i bước (BFS trên claim_neighbors), chỉ trong thành phần liên thông của start.
    # Trả về danh sách tầng từ NGOÀI VÀO TRONG; mỗi phần tử (claim_id, con), con = láng giềng của claim ở tầng i+1.
    # Claim ở tầng ngoài cùng có con rỗng. Phần tử cuối cùng là [(start, con_của_start)].
    # Thứ tự trong mỗi tầng: theo claim_id tăng dần (tất định).
```

`pipeline.py` của Tuấn dùng `summary_plan` như sau: claim không có con thì "tóm tắt" chính là văn bản claim (không gọi LLM); claim có con thì gọi Prompt 5 với tóm tắt của các con và văn bản claim. Một claim ở tầng i+1 có thể là con của nhiều claim ở tầng i; tóm tắt của nó chỉ tính một lần.

## File đồ thị (chốt cùng PR này; P8 và Đ7/N5 dùng)

`outputs/graphs/<cấu hình>_<split>.jsonl`, mỗi dòng một câu hỏi:

```json
{
  "question_idx": "drug_121", "config": "Full", "chunk_ids": ["drug_121_s03_c00", "..."],
  "claims": [{"claim_id": "c0", "text": "...", "sources": ["drug_121_s03_c00"],
              "subject": "...", "predicate": "...", "object": "...", "triple_source": "p6", "score": 0.93}],
  "nodes": [{"node_id": 0, "name": "vitamin C", "members": ["vitamin C", "Vitamin C"], "numeric": false}],
  "edges": [{"claim_id": "c0", "u": 0, "v": 3}],
  "top_claims": ["c0", "c4"],
  "coi_scores": {"c0": 0.81, "c4": 0.42},
  "claims_of_interest": ["c0"],
  "layers": {"c0": [["c7"], ["c4", "c5"], ["c0"]]},
  "summaries": {"c0": "..."},
  "compressed": false
}
```

- `claim_id` là `c<số>` theo thứ tự sau khi gộp trùng, chỉ duy nhất trong một câu hỏi.
- `sources` gồm mọi đoạn có claim đã gộp vào claim này (cần cho độ đa dạng nguồn).
- `layers` ghi từ ngoài vào trong, phần tử cuối là `[claim of interest]`.
- `triple_source`: `p6`, `6a`, `6b`, `rule` (xem Đ14).
- `question_idx`, `config`, `chunk_ids`, `coi_scores` (điểm reranker của tóm tắt thử), `summaries` và `compressed` do `pipeline.py` điền (cần LLM hoặc reranker); các trường còn lại sinh từ các hàm ở trên.

Thêm hàm `graph_record(...)` dựng đúng dict này nếu tiện, nhưng không bắt buộc. Bắt buộc là **test đọc lại một bản ghi mẫu** và kiểm tra đủ trường, để P8 viết `graph_stats.py` dựa vào.

## Test bắt buộc (`tests/test_claims_graph.py`)

Dùng vector nhỏ dựng tay (2–3 chiều, đã chuẩn hóa), không nạp model.

1. `normalize_claim`: chữ hoa và thường, NFC so với NFD của cùng một câu có dấu, khoảng trắng thừa.
2. `merge_duplicate_claims`: trùng sau chuẩn hóa; trùng theo cosine; gộp bắc cầu A~B, B~C thì A, B, C cùng nhóm; claim không trùng giữ nhóm riêng.
3. `is_numeric_entity`: `"75 mg"` (2 số / 4 ký tự: không quá 50%, False), `"500"` (True), `"24-28"` (4/5, True), `"vitamin B12"` (False).
4. `cluster_entities`: hai tên có cosine 0,9 cùng cụm; cosine 0,7 khác cụm; hai thực thể số khác tên (`"500"`, `"24-28"`) dù cosine 1,0 vẫn khác cụm; hai tên số giống hệt (`"500"`, `"500"`) cùng cụm; mã cụm đánh từ 0 theo lần xuất hiện.
5. `build_graph` + `claim_neighbors`: đồ thị 4 claim dựng tay (có một cặp nhiều cạnh giữa hai nút, một vòng tự thân), kiểm tra láng giềng đúng.
6. `select_claims_of_interest`: ví dụ bài báo: claim xếp thứ 2 là láng giềng của claim thứ 1 thì bị loại, claim thứ 3 không phải láng giềng thì giữ.
7. `summary_plan`: đường thẳng a–b–c (start a): `[[("c", [])], [("b", ["c"])], [("a", ["b"])]]`; một claim ở thành phần liên thông khác không xuất hiện; chu trình không làm lặp vô hạn.

## Ghi chú

- Thêm `scipy` vào `requirements.txt` trong PR này.
- **Không** dùng khoảng cách Levenshtein (phụ lục A.4: thực thể y khoa khác một ký tự có thể khác nghĩa).
- `networkx` không có trong `requirements.txt`; dùng `dict` và `set` là đủ, không thêm thư viện.
- Ngưỡng 0,8 (thực thể) và 0,95 (claim) là tham số, không sửa giá trị mặc định khi chưa có quyết định của Tuấn.
