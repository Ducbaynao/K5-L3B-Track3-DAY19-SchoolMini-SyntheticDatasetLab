# LAB 19 — Sinh và lọc lời giải tìm đường trên bản đồ lưới

**Nhóm:** `DucQuan` · **Lớp:** `L3B` · **Thành viên:** Phạm Lý Ngọc Đức (`2A202603991`) & Nguyễn Anh Quân (`2A202603892`).

## 1. Đề tài và mục tiêu

Nhóm chọn bài toán **tìm đường trên bản đồ lưới chữ nhật 2D** gồm điểm bắt đầu `S`, đích `G`, ô trống `.` và vật cản `#` (theo [PHAN_CONG.md](../PHAN_CONG.md)). Model nhận bản đồ và trả về chuỗi bước `U/D/L/R` (mỗi bước 1 ô) dưới dạng JSON duy nhất `{"moves": "..."}`.

1. **Environment và Verifier (`submission/environment.py`, `submission/verifier.py` — Đức phụ trách):** Sinh bản đồ tái lập theo `seed`, dùng BFS xác nhận có đường đi trước khi giao task (không đưa lời giải BFS vào prompt), và mô phỏng từng bước để phân biệt lời giải hợp lệ với các lỗi định dạng hoặc va chạm/lệch đích.
2. **Dataset (`submission/generate.py`, `submission/evaluate.py`, `submission/adapter.py`, `submission/data/` — Quân phụ trách):** Dựng prompt kèm tọa độ hàng/cột, gọi model qua nhiều lượt, lưu toàn bộ `raw_output` nguyên bản, tách riêng lỗi API và chấm/lọc offline qua verifier để tạo tập giữ (`accepted.jsonl`) và tập loại (`rejected.jsonl`).

## 2. Thiết kế Environment, Verifier và Ca thử lừa

- **Environment (`submission/environment.py`):**
  - `validate_grid(grid)` kiểm tra lưới chữ nhật khác rỗng, chỉ gồm `S`, `G`, `.`, `#`, có đúng một `S` và một `G`.
  - `generate_task(seed, size=5, obstacle_rate=0.2, max_attempts=1000)` dùng `random.Random(seed)` sinh bản đồ và kiểm tra khả thi bằng `solve_bfs(grid)`, trả về `{task_id, seed, grid}`.
- **Verifier (`submission/verifier.py`, chi tiết tại [VERIFIER_NOTES.md](VERIFIER_NOTES.md)):**
  - `verify(grid, raw_output, max_steps=100) -> {"pass": bool, "reason": str}` (lỗi cấu hình ném `ValueError`, không tính model FAIL).
  - Yêu cầu đúng 1 JSON object không code fence, không văn bản thừa, không trùng key (`object_pairs_hook`), chỉ có duy nhất khóa `"moves"` kiểu chuỗi không rỗng, chỉ chứa `U/D/L/R` và không dài quá `max_steps`.
  - Mô phỏng toàn bộ chuỗi bước từ `S`: không ra biên (`out_of_bounds`), không đụng `#` (`hit_wall`), không PASS sớm khi đi ngang `G`; chỉ trả `valid_path` khi vị trí cuối cùng đúng tại `G`. Không yêu cầu đường ngắn nhất.
- **Tóm tắt 23 ca thử lừa (`submission/tests/verifier_cases.jsonl`):** Bao gồm output rỗng, JSON lỗi, markdown fence, key trùng (`duplicate_json_key`), JSON array, tự khai `{"pass": true}` (`missing_moves_field` / `extra_fields`), `moves` sai kiểu/ký tự thường/quá bước, đâm tường, ra biên, đi qua `G` rồi rời khỏi `G` (`did_not_reach_goal`), và đường hợp lệ dài hơn BFS (`valid_path`). Toàn bộ 23/23 ca đều khớp kết quả mong đợi.

## 3. Lệnh chạy, kiểm thử và chấm lại offline

- Phần environment, verifier, test và **chấm lại dataset** chỉ dùng thư viện chuẩn Python (không cần cài gói ngoài hay API key). Chạy từ thư mục gốc repository:

```powershell
# 1. Chạy toàn bộ unit test (environment + verifier + pipeline chấm lại)
python -m unittest discover -s submission/tests -v

# 2. Chấm thử CLI của environment & verifier với seed 19
python submission/environment.py --seed 19
python submission/verifier.py --seed 19 --output '{\"moves\":\"LUUUUR\"}'

# 3. Chấm lại toàn bộ dữ liệu đã sinh (100% offline, KHÔNG gọi model lại)
python submission/evaluate.py --input submission/data/raw_runs.jsonl

# 4. (Tuỳ chọn) Sinh lại dữ liệu bằng Gemini (cần cài `openai` và đặt GEMINI_API_KEY trong .env)
python submission/generate.py --num-tasks 15 --runs-per-task 3 --size 5 --obstacle-prob 0.24 --seed 3000 --temperature 0.7 --min-interval 4.2
```

- Kết quả `python -m unittest discover -s submission/tests -v`: **Ran 13 tests — OK** (`5` test `environment`, `6` test `verifier` gồm `23` ca trong `verifier_cases.jsonl`, và `2` test `pipeline`).

## 4. Cấu hình model, hiệu chỉnh độ khó & Số liệu dataset

- **Model & cấu hình chính thức:** `gemini-3.1-flash-lite` qua Gemini OpenAI-compatible API, `temperature = 0.7`, `max_tokens = 512`, `max_steps = 20`, `15` bản đồ `5×5` (`obstacle_rate = 0.24`, `seed 3000..3014`) × `3` lượt.
- **Hiệu chỉnh qua chạy thử pilot:**
  - Pilot 1 (`7×7`, `obstacle_rate = 0.28`, chưa đánh số cột): `0/15` (`0.00%` PASS; `hit_wall`: 11, `did_not_reach_goal`: 3, `out_of_bounds`: 1) — quá khó với model lite.
  - Pilot 2 (`5×5`, `obstacle_rate = 0.22`, thêm chỉ số cột & tọa độ `S`/`G`, không kèm đường BFS): `8/15` (`53.33%` PASS; `2` all-PASS, `2` mixed, `1` all-FAIL).
- **Số liệu chạy chính thức (tái hiện từ `submission/evaluate.py`, nguồn [data/summary.json](data/summary.json)):**

| Chỉ số | Giá trị | Ghi chú |
|---|---:|---|
| Tổng lượt gọi model (`total_calls`) | **45** | 15 bản đồ × 3 lượt (`seed 3000..3014`) |
| Lỗi gọi API (`api_errors`) | **0** | Tách riêng tại `api_errors.jsonl`, không tính thành FAIL |
| Số output nhận được và đem chấm *(mẫu số)* | **45** | `total_calls - api_errors` |
| Số mẫu được giữ (`PASS`) | **8** | Lưu tại `submission/data/accepted.jsonl` |
| Số mẫu bị loại (`FAIL`) | **37** | Lưu tại `submission/data/rejected.jsonl` |
| **Tỷ lệ PASS** (`PASS / output đã chấm`) | **17.78%** | `8 / 45` (`verifier_source`: `submission/verifier.py`) |
| Phân loại theo bản đồ (15 bản đồ) | `2` all-PASS · `2` mixed · `11` all-FAIL | |

- **Lý do bị loại (`37` mẫu FAIL):** `hit_wall`: **27** · `out_of_bounds`: **5** · `did_not_reach_goal`: **5**.
- **Ví dụ mẫu giữ / loại thực tế:**
  - **PASS:** `grid-5-0.24-3003` r1 (`S=(3,2)`, `G=(2,4)`) → `{"moves": "URR"}` → `PASS (valid_path)`.
  - **Mixed trên cùng bản đồ:** `grid-5-0.24-3008` (`S=(1,3)`, `G=(3,0)`): r1 trả `{"moves": "LLLDD"}` → **`PASS (valid_path)`**; r2/r3 trả `{"moves": "LLLD"}` → **`FAIL (did_not_reach_goal)`**. Tương tự `grid-5-0.24-3013`: r2 trả `{"moves": "UL"}` → **`PASS`**, r1/r3 trả `{"moves": "ULL"}` → **`FAIL (out_of_bounds)`**.
  - **FAIL (`hit_wall`):** `grid-5-0.24-3000` r1 → `{"moves": "UURRRU"}` (đâm tường `#`).

## 5. Giới hạn & Ghi chú sử dụng AI

- **Giới hạn hiện tại:** Verifier chỉ kiểm tra định dạng JSON và mô phỏng đường đi, chưa đánh giá lập luận hay độ dài tối ưu so với BFS; dataset mới chạy trên lưới vuông `5×5` với `gemini-3.1-flash-lite` (`8` mẫu PASS), chưa phủ lưới lớn (`>= 7×7`), lưới chữ nhật hoặc bước fine-tune trên `accepted.jsonl`.
- **Ghi chú sử dụng AI:** Cả hai thành viên đều có sử dụng AI coding assistant để hỗ trợ viết code (`environment.py`/`verifier.py`/`generate.py`/`evaluate.py`), ca kiểm thử và tài liệu; toàn bộ unit test, CLI, ca thử lừa và lượt sinh/chấm dữ liệu đều đã được chạy thực tế và tái kiểm chứng trên mã nguồn nộp bài.
