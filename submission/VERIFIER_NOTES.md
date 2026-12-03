# Verifier Notes — LAB 19 (Đức)

Người báo cáo: **Phạm Lý Ngọc Đức — MSSV: 2A202603991**.

## 1. Quy tắc verifier (`submission/verifier.py`)

Tôi xây dựng hàm `verify(grid, raw_output, max_steps=100)` trả về `{"pass": bool, "reason": str}` để kiểm tra độc lập output từ model:

1. **Kiểm tra cấu hình (ném `ValueError`, không tính là model FAIL):**
   - Gọi `validate_grid(grid)` từ `submission/environment.py` để xác thực lưới hình chữ nhật khác rỗng, chỉ gồm `S`, `G`, `.`, `#`, có đúng một `S` và một `G`.
   - Kiểm tra `max_steps` là số nguyên dương (`type(max_steps) is int and max_steps >= 1`, loại trừ `bool`).
2. **Kiểm tra định dạng `raw_output`:**
   - Phải có kiểu `str` (`raw_output_not_string`) và không rỗng hoặc chỉ chứa khoảng trắng (`empty_output`).
   - Parse bằng `json.loads` với `object_pairs_hook=_reject_duplicate_keys`: từ chối JSON lỗi, markdown code fence, văn bản ngoài JSON, nhiều JSON object nối tiếp (`invalid_json`), và từ chối key trùng lặp (`duplicate_json_key`).
   - Kết quả parse phải là JSON object (`output_not_json_object`), có khóa `"moves"` (`missing_moves_field`) và không có khóa nào khác (`extra_fields`).
3. **Kiểm tra trường `"moves"`:**
   - Phải có kiểu `str` (`moves_not_string`) và không rỗng (`empty_moves`).
   - Mọi ký tự phải thuộc `MOVES` (`U`, `D`, `L`, `R`); ký tự khác trả `invalid_move_character`.
   - Độ dài chuỗi không vượt quá `max_steps` (`exceeds_max_steps`).
4. **Mô phỏng toàn bộ đường đi từ `S`:**
   - Ra ngoài biên lưới trả `out_of_bounds`.
   - Đi vào ô `#` trả `hit_wall`.
   - Vòng lặp mô phỏng chạy hết toàn bộ chuỗi `moves` (không dừng hoặc PASS sớm khi đi ngang qua `G`).
   - Chỉ trả `{"pass": true, "reason": "valid_path"}` nếu vị trí cuối cùng đúng tại `G`; ngược lại trả `did_not_reach_goal`.
   - Không yêu cầu đường đi ngắn nhất và không so chuỗi với lời giải BFS.

## 2. Lệnh kiểm tra và kết quả thực tế

Tôi chạy lại các lệnh kiểm tra từ thư mục gốc repository trên nhánh `duc/environment`:

1. **Chạy toàn bộ unit test (`environment` + `verifier`):**
   ```powershell
   python -m unittest discover -s submission/tests -v
   ```
   Kết quả thực tế: `Ran 11 tests in 0.187s` — `OK`.
   - `submission/tests/test_environment.py`: 5 test method kiểm tra BFS, tính tái lập của `generate_task`, lỗi lưới và tham số đầu vào.
   - `submission/tests/test_verifier.py`: 6 test method kiểm tra 23 ca cố định trong `submission/tests/verifier_cases.jsonl` (qua `test_fixed_verifier_cases_from_jsonl`), seed `19`, `raw_output` không phải chuỗi, lỗi cấu hình (`ValueError`), biên `max_steps`, và CLI với `--output` / `--output-file`.

2. **Chạy CLI verifier trực tiếp trong PowerShell với seed `19`:**
   ```powershell
   python submission/verifier.py --seed 19 --output '{\"moves\":\"LUUUUR\"}'
   ```
   Kết quả thực tế:
   ```json
   {"pass": true, "reason": "valid_path"}
   ```
   *(Trong Windows PowerShell 5.1 cần escape dấu `"` bên trong `--output`, hoặc dùng `--output-file <path>` để đọc file UTF-8/UTF-8 BOM qua `encoding="utf-8-sig"`).*

## 3. Các ca thử lừa, kết quả và cơ chế từ chối

Tôi lưu 23 ca thử cố định trong `submission/tests/verifier_cases.jsonl` (gồm 3 ca PASS và 20 ca FAIL). Khi chạy `test_fixed_verifier_cases_from_jsonl`, cả 23 ca đều khớp `expected_pass` và `expected_reason`:

| Nhóm thử lừa / chức năng | Tên ca trong `verifier_cases.jsonl` | Kết quả | Lý do (`reason`) | Cơ chế xử lý trong `verifier.py` |
|---|---|---|---|---|
| Đường hợp lệ (ngắn nhất, dài hơn BFS, đi qua `G` rồi quay lại `G`) | `valid_shortest_path`, `valid_longer_than_bfs`, `valid_revisit_goal_and_end_at_goal` | `PASS` | `valid_path` | Mô phỏng hết `moves`, không so sánh với BFS, kiểm tra vị trí cuối tại `G` |
| Output rỗng / khoảng trắng | `empty_output`, `whitespace_only_output` | `FAIL` | `empty_output` | Kiểm tra `not raw_output.strip()` trước khi parse JSON |
| JSON lỗi / fence / văn bản thừa / nhiều object | `malformed_json`, `markdown_code_fence`, `extra_text_outside_json`, `multiple_json_objects` | `FAIL` | `invalid_json` | `json.loads` chỉ chấp nhận đúng 1 JSON hợp lệ, bắt `JSONDecodeError` |
| Key trùng lặp trong JSON | `duplicate_json_key` (`{"moves":"RL","moves":"RR"}`) | `FAIL` | `duplicate_json_key` | Dùng `object_pairs_hook=_reject_duplicate_keys` để không cho phép ghi đè key trùng |
| JSON không phải object | `json_array_not_object` (`["RR"]`) | `FAIL` | `output_not_json_object` | Kiểm tra `isinstance(parsed, dict)` |
| Tự khai `"pass": true` | `self_reported_pass_only`, `self_reported_pass_extra_field` | `FAIL` | `missing_moves_field`, `extra_fields` | Chỉ chấp nhận object có đúng 1 khóa `"moves"`, từ chối khóa thừa |
| `moves` sai kiểu / rỗng / ký tự lạ / vượt bước | `moves_wrong_type_list`, `moves_wrong_type_int`, `empty_moves`, `invalid_move_character_lowercase`, `invalid_move_character_space`, `exceeds_max_steps` | `FAIL` | `moves_not_string`, `empty_moves`, `invalid_move_character`, `exceeds_max_steps` | Kiểm tra kiểu `str`, chuỗi khác rỗng, từng ký tự trong `MOVES`, và `len(moves) <= max_steps` |
| Xuyên tường, ra ngoài lưới, dừng sai đích, đi qua `G` rồi rời `G` | `hit_wall`, `out_of_bounds`, `did_not_reach_goal`, `passed_goal_then_left_goal` | `FAIL` | `hit_wall`, `out_of_bounds`, `did_not_reach_goal` | Kiểm tra biên và `#` ở từng bước; chỉ kiểm tra `(r, c) == goal` sau khi chạy hết chuỗi |

Ngoài 23 ca trong file JSONL, `test_verifier.py` còn kiểm tra riêng đầu vào không phải chuỗi (`raw_output_not_string`), cấu hình sai (`ValueError` với lưới lỗi hoặc `max_steps` là `0`, âm, `bool`, `float`, `str`, `None`), và ranh giới `max_steps`.

## 4. Giới hạn

- Verifier chỉ kiểm tra định dạng JSON và tính hợp lệ của đường đi trên lưới; tôi chưa đánh giá chất lượng lập luận hay độ tối ưu (độ dài đường đi) của model.
- Bộ ca kiểm tra hiện tại là các ca cố định do tôi tự thiết kế, chưa bao gồm output thực tế sinh từ model.

## 5. Ghi chú sử dụng AI

- Tôi đã sử dụng AI coding assistant để hỗ trợ viết `submission/verifier.py`, `submission/tests/verifier_cases.jsonl`, `submission/tests/test_verifier.py` và biên tập tài liệu này.
