# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): `DucQuan`
- Lớp: `L3B`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): `https://github.com/Ducbaynao/K5-L3B-Track3-DAY19-SchoolMini-SyntheticDatasetLab`
- Task nhóm chọn: Sinh và lọc lời giải tìm đường trên bản đồ lưới (`S`, `G`, `.`, `#`) theo chuỗi bước `U/D/L/R` (đã thống nhất trong `PHAN_CONG.md`).

## Thành viên

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Phạm Lý Ngọc Đức | 2A202603991 | Environment, BFS kiểm tra khả thi, verifier và kiểm tra các ca thử lừa |
|   2 | Nguyễn Anh Quân | 2A202603892 | Prompt, gọi model, lưu output nguyên bản, chấm/lọc offline, thống kê và README |
|   3 | | | |

## Cá nhân

## PhamLyNgocDuc-2A202603991

### Phần việc phụ trách

Tôi phụ trách Phần 1 (environment, verifier và kiểm tra các ca thử lừa), gồm `submission/environment.py`, `submission/verifier.py`, `submission/VERIFIER_NOTES.md`, `submission/tests/test_environment.py`, `submission/tests/test_verifier.py`, `submission/tests/verifier_cases.jsonl` và phần tài liệu tương ứng trong `TEAM.md` / `submission/README.md`.

### Đóng góp cụ thể

- **Sinh bản đồ có seed và kiểm tra khả thi bằng BFS (`submission/environment.py`):** Tôi viết hàm `validate_grid(grid)` để kiểm tra lưới hình chữ nhật khác rỗng, chỉ chứa `S`, `G`, `.`, `#` và có đúng một `S`, một `G`. Hàm `generate_task(seed, size=5, obstacle_rate=0.2, max_attempts=1000)` dùng `random.Random(seed)` để chọn ngẫu nhiên vị trí `S`, `G` và sinh vật cản `#` theo xác suất `obstacle_rate`, sau đó gọi `solve_bfs(grid)` để bảo đảm bản đồ có đường đi hợp lệ trước khi trả về `{task_id, seed, grid}` (không đưa lời giải BFS vào task giao cho model).
- **Verifier mô phỏng đường đi (`submission/verifier.py`):** Tôi xây dựng `verify(grid, raw_output, max_steps=100)` trả về `{"pass": bool, "reason": str}` theo các điều kiện thực tế trong code:
  - Kiểm tra cấu hình bằng `validate_grid(grid)` và kiểm tra `max_steps` là số nguyên dương (`type(max_steps) is int and max_steps >= 1`, loại trừ `bool`); cấu hình sai ném `ValueError`, không tính là model FAIL.
  - Kiểm tra `raw_output` là `str` không rỗng (`raw_output_not_string`, `empty_output`), parse bằng `json.loads` với `object_pairs_hook` để từ chối JSON lỗi/markdown fence/văn bản thừa/nhiều JSON object (`invalid_json`), key trùng (`duplicate_json_key`), giá trị không phải JSON object (`output_not_json_object`), thiếu khóa `"moves"` (`missing_moves_field`) hoặc có khóa thừa (`extra_fields`).
  - Kiểm tra `moves` là `str` không rỗng (`moves_not_string`, `empty_moves`), chỉ gồm `U/D/L/R` (`invalid_move_character`) và dài không quá `max_steps` (`exceeds_max_steps`).
  - Mô phỏng toàn bộ chuỗi bước từ `S`: vượt biên trả `out_of_bounds`, chạm `#` trả `hit_wall`, không PASS sớm khi đi ngang qua `G`, chỉ trả `valid_path` (`pass: true`) khi vị trí cuối cùng ở `G`, ngược lại trả `did_not_reach_goal`. Không yêu cầu đường ngắn nhất.
- **Các ca thử lừa tiêu biểu (`submission/tests/verifier_cases.jsonl`):** Tôi kiểm thử 23 ca cố định gồm `duplicate_json_key` (`{"moves":"RL","moves":"RR"}` -> `duplicate_json_key`), `self_reported_pass_only` (`{"pass":true}` -> `missing_moves_field`), `self_reported_pass_extra_field` (`{"moves":"RR","pass":true}` -> `extra_fields`), `markdown_code_fence` (-> `invalid_json`), `passed_goal_then_left_goal` (`["S.G."]` với `"RRR"` -> `did_not_reach_goal`), `hit_wall`, `out_of_bounds`, và đường hợp lệ dài hơn BFS (`valid_longer_than_bfs` -> `valid_path`).
- **Hỗ trợ AI:** Tôi có sử dụng AI coding assistant để hỗ trợ viết code, ca kiểm tra và tài liệu cho phần environment và verifier.

### Bằng chứng

- **Commit:** `b45b10e` (`Add grid environment and path verifier`) và `909a762` (`Complete Duc identity and lab documentation`) trên nhánh `duc/environment`.
- **Lệnh kiểm tra unit test:** `python -m unittest discover -s submission/tests -v` (5 test trong `test_environment.py` và 6 test trong `test_verifier.py`, gồm toàn bộ 23 ca trong `verifier_cases.jsonl`).
- **Lệnh CLI đã chạy:** `python submission/environment.py --seed 19` và `python submission/verifier.py --seed 19 --output '{\"moves\":\"LUUUUR\"}'`.

## NguyenAnhQuan-2A202603892

### Phần việc phụ trách

Tôi phụ trách Phần 2 (prompt, gọi model, lưu output nguyên bản, chấm/lọc dataset, thống kê và hoàn thiện README tích hợp): `submission/adapter.py`, `submission/generate.py`, `submission/evaluate.py`, `submission/data/`, `submission/tests/test_pipeline.py` và phần dataset trong `submission/README.md`.

### Đóng góp cụ thể

- Thiết kế `submission/generate.py` và `submission/adapter.py` nối trực tiếp với `environment.generate_task()` của Đức: dựng prompt kèm chỉ số hàng/cột và tọa độ `S`/`G` (tuyệt đối không đưa lời giải BFS vào prompt), ép format JSON `{"moves": "..."}`.
- Chạy hiệu chỉnh độ khó từ pilot (`7×7`, `obstacle_rate=0.28` -> `0/15` PASS; `5×5`, `obstacle_rate=0.22` -> `8/15` PASS) trước khi chạy bộ chính thức `15` bản đồ `5×5` (`obstacle_rate=0.24`, `seed 3000..3014`) × `3` lượt = `45` lượt gọi `gemini-3.1-flash-lite` (`temperature=0.7`, `max_steps=20`), lưu đủ `raw_output` nguyên bản và tách riêng lỗi API (`api_errors`).
- Xây dựng `submission/evaluate.py` chấm lại 100% offline qua `submission/verifier.py` của Đức: thu được `45` output đã chấm (`0` lỗi API), **`8` PASS (`17.78%`)** tại `submission/data/accepted.jsonl`, **`37` FAIL** (`hit_wall`: 27, `out_of_bounds`: 5, `did_not_reach_goal`: 5) tại `submission/data/rejected.jsonl`; trong đó có `2` bản đồ mixed (`grid-5-0.24-3008`, `grid-5-0.24-3013`) có cả mẫu PASS và FAIL trên cùng lưới.
- **Hỗ trợ AI:** Đã sử dụng trợ lý lập trình AI hỗ trợ viết pipeline Python, unit test `test_pipeline.py` và tổng hợp tài liệu; toàn bộ số liệu đều được chạy thật và kiểm chứng lại offline.

### Bằng chứng

- **Dữ liệu & Code:** `submission/generate.py`, `submission/evaluate.py`, `submission/adapter.py`, `submission/data/raw_runs.jsonl`, `submission/data/accepted.jsonl`, `submission/data/rejected.jsonl`, `submission/data/api_errors.jsonl`, `submission/data/summary.json`, `submission/README.md`.
- **Lệnh chấm lại hoàn toàn offline (tái hiện 8/45 PASS, 37/45 FAIL không cần API key):** `python submission/evaluate.py --input submission/data/raw_runs.jsonl`.
- **Lệnh kiểm thử toàn bộ nhóm:** `python -m unittest discover -s submission/tests -v` (`Ran 13 tests` — OK).
- **Phần chưa thực hiện:** Chưa chạy thử trên lưới kích thước lớn (`>= 7×7`) với model reasoning mạnh hơn và chưa fine-tune model trên `accepted.jsonl`.
