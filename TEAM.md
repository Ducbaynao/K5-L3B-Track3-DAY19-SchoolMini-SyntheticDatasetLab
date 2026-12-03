# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): `[CẦN ĐIỀN: TenNhom]`
- Lớp: `[CẦN ĐIỀN: L3A hoặc L3B]`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): `[CẦN ĐIỀN: link repo / nơi nộp]`
- Task nhóm chọn: Sinh và lọc lời giải tìm đường trên bản đồ lưới (`S`, `G`, `.`, `#`) theo chuỗi bước `U/D/L/R` (đã thống nhất trong `PHAN_CONG.md`).

## Thành viên

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Phạm Lý Ngọc Đức | 2A202603991 | Environment, BFS kiểm tra khả thi, verifier và kiểm tra các ca thử lừa |
|   2 | `[CẦN ĐIỀN: Họ và tên đầy đủ của Quân]` | `[CẦN ĐIỀN: MSSV của Quân]` | Dự kiến theo `PHAN_CONG.md`: prompt, gọi model, lưu output, chấm/lọc, thống kê và viết README |
|   3 | | | |

## Cá nhân

## PhamLyNgocDuc-2A202603991

### Phần việc phụ trách

Tôi phụ trách Phần 1 (environment, verifier và kiểm tra các ca thử lừa), gồm các file đã có trong commit `b45b10e` (`submission/environment.py`, `submission/verifier.py`, `submission/VERIFIER_NOTES.md`, `submission/tests/test_environment.py`, `submission/tests/test_verifier.py`, `submission/tests/verifier_cases.jsonl`) và phần cập nhật tài liệu chưa commit (`TEAM.md`, `submission/VERIFIER_NOTES.md`, `submission/README.md`).

### Đóng góp cụ thể

- **Sinh bản đồ có seed và kiểm tra khả thi bằng BFS (`submission/environment.py`):** Tôi viết hàm `validate_grid(grid)` để kiểm tra lưới hình chữ nhật khác rỗng, chỉ chứa `S`, `G`, `.`, `#` và có đúng một `S`, một `G`. Hàm `generate_task(seed, size=5, obstacle_rate=0.2, max_attempts=1000)` dùng `random.Random(seed)` để chọn ngẫu nhiên vị trí `S`, `G` và sinh vật cản `#` theo xác suất `obstacle_rate`, sau đó gọi `solve_bfs(grid)` để bảo đảm bản đồ có đường đi hợp lệ trước khi trả về `{task_id, seed, grid}` (không đưa lời giải BFS vào task giao cho model).
- **Verifier mô phỏng đường đi (`submission/verifier.py`):** Tôi xây dựng `verify(grid, raw_output, max_steps=100)` trả về `{"pass": bool, "reason": str}` theo các điều kiện thực tế trong code:
  - Kiểm tra cấu hình bằng `validate_grid(grid)` và kiểm tra `max_steps` là số nguyên dương (`type(max_steps) is int and max_steps >= 1`, loại trừ `bool`); cấu hình sai ném `ValueError`, không tính là model FAIL.
  - Kiểm tra `raw_output` là `str` không rỗng (`raw_output_not_string`, `empty_output`), parse bằng `json.loads` với `object_pairs_hook` để từ chối JSON lỗi/markdown fence/văn bản thừa/nhiều JSON object (`invalid_json`), key trùng (`duplicate_json_key`), giá trị không phải JSON object (`output_not_json_object`), thiếu khóa `"moves"` (`missing_moves_field`) hoặc có khóa thừa (`extra_fields`).
  - Kiểm tra `moves` là `str` không rỗng (`moves_not_string`, `empty_moves`), chỉ gồm `U/D/L/R` (`invalid_move_character`) và dài không quá `max_steps` (`exceeds_max_steps`).
  - Mô phỏng toàn bộ chuỗi bước từ `S`: vượt biên trả `out_of_bounds`, chạm `#` trả `hit_wall`, không PASS sớm khi đi ngang qua `G`, chỉ trả `valid_path` (`pass: true`) khi vị trí cuối cùng ở `G`, ngược lại trả `did_not_reach_goal`. Không yêu cầu đường ngắn nhất.
- **Các ca thử lừa tiêu biểu (`submission/tests/verifier_cases.jsonl`):** Tôi kiểm thử các ca như `duplicate_json_key` (`{"moves":"RL","moves":"RR"}` -> `duplicate_json_key`), `self_reported_pass_only` (`{"pass":true}` -> `missing_moves_field`), `self_reported_pass_extra_field` (`{"moves":"RR","pass":true}` -> `extra_fields`), `markdown_code_fence` (-> `invalid_json`), `passed_goal_then_left_goal` (`["S.G."]` với `"RRR"` -> `did_not_reach_goal`), `hit_wall`, `out_of_bounds`, và đường hợp lệ dài hơn BFS (`valid_longer_than_bfs` -> `valid_path`).
- **Hỗ trợ AI:** Tôi có sử dụng AI coding assistant để hỗ trợ viết code, ca kiểm tra và tài liệu cho phần environment và verifier.

### Bằng chứng

- **Commit đã lưu:** `b45b10e` (`Add grid environment and path verifier`) trên nhánh `duc/environment` chứa 6 file code, test và ghi chú verifier ban đầu.
- **Thay đổi chưa commit:** Cập nhật báo cáo trong `TEAM.md`, `submission/VERIFIER_NOTES.md` và tạo mới `submission/README.md`.
- **Lệnh kiểm tra unit test đã chạy:**
  ```powershell
  python -m unittest discover -s submission/tests -v
  ```
  Kết quả: `Ran 11 tests in 0.187s` — `OK` (5 test trong `test_environment.py` và 6 test trong `test_verifier.py`, trong đó `test_fixed_verifier_cases_from_jsonl` kiểm tra toàn bộ 23 ca trong `submission/tests/verifier_cases.jsonl`).
- **Lệnh CLI đã chạy:**
  ```powershell
  python submission/environment.py --seed 19
  python submission/verifier.py --seed 19 --output '{\"moves\":\"LUUUUR\"}'
  ```
  Kết quả: `environment.py` in task `grid-5-0.2-19` với lời giải tham chiếu `LUUUUR`; `verifier.py` trả về `{"pass": true, "reason": "valid_path"}`.
- **Phần chưa chạy:** Chưa có số liệu sinh và lọc output từ model tại thời điểm viết báo cáo (phần dataset do Quân phụ trách theo `PHAN_CONG.md` chưa thực hiện).

## [CẦN ĐIỀN: HoTenKhongDau-MSSV của Quân]

Phần báo cáo cá nhân của Quân sẽ do Quân tự điền sau khi hoàn thành phần prompt, gọi model và lọc dataset.
