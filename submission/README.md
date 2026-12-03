# LAB 19 · Sinh và Lọc Lời giải Tìm đường trên Bản đồ Lưới

## 1. Đề tài & Cấu trúc bài nộp

Nhóm thực hiện bài toán **tìm đường trên bản đồ lưới 2D** (`S`: xuất phát, `G`: đích, `.`: ô trống, `#`: vật cản) với tập bước đi `U/D/L/R` (mỗi bước 1 ô) và định dạng JSON bắt buộc `{"moves": "..."}`.

- `submission/environment.py`: Sinh bản đồ ngẫu nhiên theo `seed` và dùng BFS kiểm tra có đường đi trước khi giao cho model (lời giải BFS **không** đưa vào prompt).
- `submission/verifier.py`: Mô phỏng từng bước trên lưới, chỉ trả `PASS` khi JSON hợp lệ và điểm dừng cuối cùng đúng tại `G`.
- `submission/adapter.py`: Cầu nối giao diện giữa environment/verifier của Đức và pipeline sinh/chấm của Quân.
- `submission/generate.py`: Dựng prompt, gọi model LLM và lưu toàn bộ thông tin cùng **output nguyên bản (`raw_output`)**.
- `submission/evaluate.py`: Chấm lại offline hoàn toàn từ `raw_output` đã lưu, lọc tập giữ (`accepted.jsonl`), tập loại (`rejected.jsonl`), tách riêng lỗi API (`api_errors.jsonl`) và xuất thống kê (`summary.json`).
- `submission/data/`: Dữ liệu chạy thật (`raw_runs.jsonl`, `accepted.jsonl`, `rejected.jsonl`, `api_errors.jsonl`, `summary.json`).
- `submission/tests/`: Unit test cho environment, verifier (`23` ca thử lừa cố định trong `verifier_cases.jsonl`) và pipeline chấm lại.

## 2. Cách chạy & Chấm lại offline

Cài phụ thuộc để gọi model (chỉ cần `openai`): `pip install openai` (nếu chỉ **chấm lại** không cần cài thêm gì ngoài Python 3.11+).

```powershell
# 1. Chạy toàn bộ unit test (environment + verifier + pipeline)
python -m unittest discover -s submission/tests -v

# 2. Chấm lại toàn bộ output đã lưu (100% offline, KHÔNG gọi model lại)
python submission/evaluate.py --input submission/data/raw_runs.jsonl

# 3. (Tuỳ chọn) Sinh lại dữ liệu mới bằng Gemini (cần GEMINI_API_KEY trong .env)
python submission/generate.py --num-tasks 15 --runs-per-task 3 --size 5 --obstacle-prob 0.24 --seed 3000 --temperature 0.7 --min-interval 4.2
```

## 3. Model, Prompt & Verifier

- **Model & cấu hình sinh:** `gemini-3.1-flash-lite` qua Google Gemini OpenAI-compatible API, `temperature = 0.7`, `max_tokens = 512`, `max_steps = 20` trên lưới `5×5` (`obstacle_rate = 0.24`, seed `3000..3014`).
- **Hiệu chỉnh độ khó qua thử nghiệm pilot:**
  - Pilot 1 (`7×7`, `obstacle_rate=0.28`, chưa ghi tọa độ cột): đạt `0/15` (`0.00%` PASS; `hit_wall`: 11, `did_not_reach_goal`: 3, `out_of_bounds`: 1).
  - Pilot 2 (`5×5`, `obstacle_rate=0.22`, bổ sung chỉ số cột và tọa độ `S`/`G` vào prompt — không chứa đường đi BFS): đạt `8/15` (`53.33%` PASS; `2` all-PASS, `2` mixed, `1` all-FAIL).
  - Bộ chính thức giữ lưới `5×5`, tăng mật độ vật cản lên `0.24` (`seed 3000..3014`).
- **Tóm tắt Verifier & Ca thử lừa (`submission/VERIFIER_NOTES.md`):**
  - Verifier chặn chặt: output rỗng/sai kiểu, JSON lỗi, markdown fence ```` ```json ````, văn bản thừa, **key trùng (`ObjectPairsHook`)**, key thừa/thiếu `moves` (chặn tự khai `{"pass": true}`), ký tự ngoài `U/D/L/R`, vượt `max_steps`, ra ngoài biên, đụng tường `#` và đi ngang qua `G` rồi rời khỏi `G`. Toàn bộ `23` ca thử lừa trong `verifier_cases.jsonl` và `11 + 2` unit test đều PASS.

## 4. Số liệu chạy chính thức & Mẫu giữ / loại

Kết quả chạy từ `python submission/evaluate.py --input submission/data/raw_runs.jsonl` trên commit nộp bài:

| Chỉ số | Giá trị | Ghi chú |
|---|---:|---|
| Tổng lượt gọi model (`total_calls`) | **45** | 15 bản đồ × 3 lượt (`seed 3000..3014`) |
| Lỗi gọi API (`api_errors`) | **0** | Tách riêng, không tính thành output FAIL |
| Số output nhận được và đem chấm *(mẫu số)* | **45** | `total_calls - api_errors` |
| Số mẫu được giữ (`PASS`) | **8** | Lưu tại `submission/data/accepted.jsonl` |
| Số mẫu bị loại (`FAIL`) | **37** | Lưu tại `submission/data/rejected.jsonl` |
| **Tỷ lệ PASS** (`PASS / output đã chấm`) | **17.78%** | `8 / 45` |
| Phân loại theo bản đồ (15 bản đồ) | `2` all-PASS · `2` mixed · `11` all-FAIL | Verifier phân biệt rõ ngay trên cùng 1 lưới ở các task mixed |

**Thống kê lý do bị loại (37 mẫu FAIL):**
- `hit_wall`: **27** (chiếm 73.0% số ca FAIL — model đếm lệch hàng/cột nên bước trúng `#`)
- `out_of_bounds`: **5** (đi vượt biên lưới `0..4`)
- `did_not_reach_goal`: **5** (không gặp tường nhưng dừng sai ô `G`)

**Ví dụ mẫu thực tế từ `accepted.jsonl` và `rejected.jsonl`:**
- **PASS:** `grid-5-0.24-3003` r1 (`S=(3,2)`, `G=(2,4)`) → `{"moves": "URR"}` → `PASS (valid_path)`.
- **Mixed (cùng bản đồ có cả PASS và FAIL):**
  - `grid-5-0.24-3008` (`S=(1,3)`, `G=(3,0)`): r1 trả `{"moves": "LLLDD"}` → **`PASS (valid_path)`**; r2 và r3 trả `{"moves": "LLLD"}` → **`FAIL (did_not_reach_goal)`**.
  - `grid-5-0.24-3013` (`S=(4,1)`, `G=(3,0)`): r2 trả `{"moves": "UL"}` → **`PASS (valid_path)`**; r1 và r3 trả `{"moves": "ULL"}` → **`FAIL (out_of_bounds)`**.
- **FAIL (`hit_wall`):** `grid-5-0.24-3000` r1 → `{"moves": "UURRRU"}` (chạm tường `#` ở hàng 0/cột 1).

## 5. Giới hạn & Phần chưa bao phủ

- Dataset hiện chỉ kiểm thử lưới vuông kích thước cố định `5×5` với `15` bản đồ (tổng `8` mẫu PASS giữ lại), chưa bao phủ lưới lớn hơn (`7×7`, `10×10`), hình chữ nhật (`R != C`) hoặc đường đi dài nhiều ngã rẽ.
- Tỷ lệ PASS mới đạt `17.78%` với model lite không bật chain-of-thought; khi tăng lên model reasoning mạnh hơn hoặc cho phép trả trường suy luận trước JSON (cần sửa rule verifier) tỷ lệ PASS sẽ cao hơn nhưng cần kiểm soát tránh lộ đáp án.
- Verifier chỉ kiểm tra tính hợp lệ đến đích trong `max_steps`, chưa đánh giá độ tối ưu so với độ dài ngắn nhất BFS.
- Toàn bộ bài nộp chỉ dừng ở sinh và lọc dataset offline theo đúng phạm vi LAB 19, chưa thực hiện bước fine-tune/SFT model trên `accepted.jsonl`.

## 6. Ghi chú sử dụng AI

- Đã sử dụng trợ lý lập trình AI hỗ trợ thiết kế cấu trúc pipeline `adapter.py`/`generate.py`/`evaluate.py`, viết test kiểm tra pipeline và rà soát tài liệu báo cáo; toàn bộ lệnh gọi Gemini API, chấm lại offline và test đều được chạy thực tế trên dữ liệu thật của nhóm.
