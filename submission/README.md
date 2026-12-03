# LAB 19 — Sinh và lọc lời giải tìm đường trên bản đồ lưới

Người báo cáo phần environment và verifier: **Phạm Lý Ngọc Đức — MSSV: 2A202603991**.

## 1. Đề tài và mục tiêu

Nhóm chúng tôi chọn bài toán tìm đường trên bản đồ lưới chữ nhật gồm điểm bắt đầu `S`, đích `G`, ô trống `.` và vật cản `#` (theo phân công trong `PHAN_CONG.md`). Mục tiêu của lab gồm hai phần:

1. **Environment và Verifier (phần tôi phụ trách):** sinh bản đồ có `seed`, kiểm tra khả thi bằng BFS trước khi giao task, và xây dựng verifier mô phỏng từng bước `U/D/L/R` để phân biệt chính xác lời giải hợp lệ với các dạng sai định dạng hoặc sai đường đi.
2. **Dataset (phần Quân dự kiến phụ trách theo `PHAN_CONG.md`):** viết prompt, gọi model trên nhiều bản đồ, lưu output nguyên bản, dùng verifier để lọc mẫu PASS/FAIL và thống kê kết quả.

## 2. Environment và verifier

- **Environment (`submission/environment.py`):**
  - `validate_grid(grid)` kiểm tra lưới hình chữ nhật khác rỗng, chỉ chứa `S`, `G`, `.`, `#`, có đúng một `S` và một `G`.
  - `generate_task(seed, size=5, obstacle_rate=0.2, max_attempts=1000)` dùng `random.Random(seed)` sinh bản đồ và dùng `solve_bfs(grid)` xác nhận có đường đi hợp lệ; task trả về gồm `task_id`, `seed`, `grid` và không kèm lời giải BFS.
- **Verifier (`submission/verifier.py`):**
  - `verify(grid, raw_output, max_steps=100)` trả về `{"pass": bool, "reason": str}`.
  - Cấu hình sai (`grid` hoặc `max_steps` không hợp lệ) ném `ValueError`, không tính là model FAIL.
  - Yêu cầu `raw_output` là chuỗi chứa đúng một JSON object hợp lệ, không trùng key, chỉ có duy nhất khóa `"moves"` kiểu chuỗi, không rỗng, chỉ chứa `U/D/L/R` và không dài quá `max_steps`.
  - Mô phỏng toàn bộ chuỗi bước từ `S`: không ra ngoài lưới (`out_of_bounds`), không đi xuyên `#` (`hit_wall`), không PASS sớm khi đi qua `G`, chỉ trả `valid_path` (`pass: true`) khi kết thúc đúng tại `G`. Không yêu cầu đường ngắn nhất.

## 3. Lệnh cài đặt, chạy và kiểm tra

Code chỉ sử dụng thư viện chuẩn Python (không cần cài đặt thêm gói ngoài). Chạy các lệnh sau từ thư mục gốc repository:

```powershell
# Sinh thử một task với seed 19 (kèm lời giải tham chiếu chỉ để debug)
python submission/environment.py --seed 19

# Chấm thử output hợp lệ cho seed 19 trên Windows PowerShell
python submission/verifier.py --seed 19 --output '{\"moves\":\"LUUUUR\"}'

# Hoặc đọc raw_output từ file UTF-8 / UTF-8 BOM
python submission/verifier.py --seed 19 --output-file path\to\output.json

# Chạy toàn bộ unit test của environment và verifier
python -m unittest discover -s submission/tests -v
```

Kết quả chạy kiểm tra thực tế trên nhánh `duc/environment`:
- `python submission/environment.py --seed 19` in ra task `grid-5-0.2-19` với lời giải tham chiếu `LUUUUR`.
- `python submission/verifier.py --seed 19 --output '{\"moves\":\"LUUUUR\"}'` trả về `{"pass": true, "reason": "valid_path"}`.
- `python -m unittest discover -s submission/tests -v` đạt `Ran 11 tests in 0.187s` — `OK` (5 test trong `test_environment.py` và 6 test trong `test_verifier.py`).

## 4. Tóm tắt ca thử lừa

Tôi đã tạo 23 ca thử cố định trong `submission/tests/verifier_cases.jsonl` (3 ca PASS và 20 ca FAIL) và kiểm tra tự động qua `test_fixed_verifier_cases_from_jsonl` (chi tiết xem tại `submission/VERIFIER_NOTES.md`):

- **Định dạng và tự khai:** output rỗng, JSON lỗi, markdown code fence, văn bản ngoài JSON, nhiều JSON object nối tiếp, key trùng (`duplicate_json_key`), JSON array thay vì object, và tự khai `"pass": true` (bị từ chối với `missing_moves_field` hoặc `extra_fields`).
- **Trường `moves`:** `moves` không phải chuỗi, chuỗi rỗng, chứa chữ thường hoặc khoảng trắng (`invalid_move_character`), hoặc vượt `max_steps` (`exceeds_max_steps`).
- **Mô phỏng đường đi:** đâm tường (`hit_wall`), ra ngoài biên (`out_of_bounds`), dừng trước đích (`did_not_reach_goal`), và đi qua `G` rồi rời khỏi `G` (`did_not_reach_goal`). Đường hợp lệ dài hơn BFS và đường quay lại kết thúc tại `G` đều đạt `valid_path`.

## 5. Tình trạng dataset và số liệu

Chưa có số liệu sinh và lọc output từ model tại thời điểm viết báo cáo.

Các bản đồ sinh bằng `generate_task` và 23 ca trong `submission/tests/verifier_cases.jsonl` chỉ dùng để kiểm thử environment và verifier, không phải dataset output từ model.

## 6. Giới hạn và ghi chú sử dụng AI

- **Giới hạn hiện tại:** Verifier chỉ kiểm tra định dạng JSON và mô phỏng đường đi, chưa đánh giá lập luận hay tính tối ưu của đường đi; phần gọi model, lưu output nguyên bản và thống kê tỷ lệ PASS/FAIL chưa được chạy.
- **Ghi chú sử dụng AI:** Tôi đã sử dụng AI coding assistant để hỗ trợ viết `submission/verifier.py`, bộ ca kiểm tra `submission/tests/verifier_cases.jsonl`, `submission/tests/test_verifier.py` và các tài liệu báo cáo phần việc của Đức.
