# Verifier Notes — LAB 19 (Đức)

## 1. Quy tắc verifier (`submission/verifier.py`)

Hàm chính: `verify(grid, raw_output, max_steps=100) -> {"pass": bool, "reason": str}`.

1. **Kiểm tra cấu hình (ném `ValueError`, không tính là model FAIL):**
   - Gọi `validate_grid(grid)` từ `submission/environment.py` để xác thực lưới chữ nhật hợp lệ, chỉ gồm `S`, `G`, `.`, `#`, có đúng một `S` và một `G`.
   - Kiểm tra `max_steps` là số nguyên dương (`type(max_steps) is int and max_steps >= 1`, loại trừ `bool`).
2. **Kiểm tra định dạng `raw_output`:**
   - Phải là `str` (`raw_output_not_string`) và không rỗng/chỉ có khoảng trắng (`empty_output`).
   - Phải là đúng một JSON object hợp lệ; từ chối JSON lỗi, markdown code fence, văn bản ngoài JSON, nhiều JSON object nối tiếp (`invalid_json`), key trùng lặp (`duplicate_json_key`), hoặc kiểu JSON không phải object (`output_not_json_object`).
   - Object phải có khóa `"moves"` (`missing_moves_field`) và không có bất kỳ trường thừa nào (`extra_fields`).
3. **Kiểm tra trường `"moves"`:**
   - Phải có kiểu `str` (`moves_not_string`), không rỗng (`empty_moves`).
   - Chỉ chứa các ký tự `U`, `D`, `L`, `R` (`invalid_move_character`).
   - Độ dài không vượt quá `max_steps` (`exceeds_max_steps`).
4. **Mô phỏng toàn bộ đường đi từ `S`:**
   - Nếu bước đi vượt biên lưới: trả `{"pass": false, "reason": "out_of_bounds"}`.
   - Nếu bước vào ô `#`: trả `{"pass": false, "reason": "hit_wall"}`.
   - Không dừng hoặc PASS sớm khi đi ngang qua `G`; mô phỏng hết chuỗi `moves`.
   - Chỉ trả `{"pass": true, "reason": "valid_path"}` nếu vị trí cuối cùng đúng tại `G`; ngược lại trả `{"pass": false, "reason": "did_not_reach_goal"}`.
   - Không yêu cầu đường ngắn nhất và không so chuỗi với lời giải BFS.

## 2. Lệnh kiểm tra và kết quả thực tế

Chạy từ thư mục gốc repository trên nhánh `duc/environment`:

1. Chạy toàn bộ unit test (`environment` + `verifier`):
   ```powershell
   python -m unittest discover -s submission/tests -v
   ```
   Kết quả: `Ran 11 tests in 0.180s` — `OK` (5 test của `test_environment.py` và 6 test của `test_verifier.py`, bao gồm kiểm tra toàn bộ 23 ca trong `submission/tests/verifier_cases.jsonl`).

2. Chạy CLI verifier trực tiếp trong PowerShell với seed `19`:
   ```powershell
   python submission/verifier.py --seed 19 --output '{\"moves\":\"LUUUUR\"}'
   ```
   Kết quả:
   ```json
   {"pass": true, "reason": "valid_path"}
   ```
   *(Lưu ý: trong Windows PowerShell 5.1, cần escape dấu `"` bên trong chuỗi `--output` khi truyền cho Python, hoặc dùng `--output-file <path>` để đọc file UTF-8/UTF-8 BOM trực tiếp).*

## 3. Các ca thử lừa, kết quả và cách vá

Bộ ca thử cố định được lưu tại `submission/tests/verifier_cases.jsonl` (23 ca), tất cả đều khớp kết quả mong đợi khi chạy `test_fixed_verifier_cases_from_jsonl`:

| Nhóm thử lừa / chức năng | Tên ca tiêu biểu | Kết quả thực tế | Lý do trả về |
|---|---|---|---|
| Đường hợp lệ & dài hơn BFS | `valid_shortest_path`, `valid_longer_than_bfs`, `valid_revisit_goal_and_end_at_goal` | `PASS` | `valid_path` |
| Output rỗng / khoảng trắng | `empty_output`, `whitespace_only_output` | `FAIL` | `empty_output` |
| JSON lỗi / fence / văn bản thừa / nhiều đáp án | `malformed_json`, `markdown_code_fence`, `extra_text_outside_json`, `multiple_json_objects` | `FAIL` | `invalid_json` |
| Key trùng lặp trong JSON | `duplicate_json_key` | `FAIL` | `duplicate_json_key` |
| JSON không phải object | `json_array_not_object` | `FAIL` | `output_not_json_object` |
| Tự khai `"pass": true` | `self_reported_pass_only`, `self_reported_pass_extra_field` | `FAIL` | `missing_moves_field` / `extra_fields` |
| `moves` sai kiểu / rỗng / ký tự lạ / quá bước | `moves_wrong_type_list`, `moves_wrong_type_int`, `empty_moves`, `invalid_move_character_lowercase`, `invalid_move_character_space`, `exceeds_max_steps` | `FAIL` | `moves_not_string` / `empty_moves` / `invalid_move_character` / `exceeds_max_steps` |
| Vi phạm vật lý / đích | `hit_wall`, `out_of_bounds`, `did_not_reach_goal`, `passed_goal_then_left_goal` | `FAIL` | `hit_wall` / `out_of_bounds` / `did_not_reach_goal` |

**Các điểm đã chặn/vá chủ động trong thiết kế:**
- **Chặn key trùng (`{"moves":"RL","moves":"RR"}`)**: `json.loads` mặc định của Python âm thầm ghi đè key sau; đã dùng `object_pairs_hook=_reject_duplicate_keys` để bắt và trả `duplicate_json_key`.
- **Chặn đi qua `G` rồi rời `G`**: vòng lặp mô phỏng chạy hết toàn bộ `moves` rồi mới kiểm tra `(r, c) == goal`, tránh PASS sớm.
- **Chặn tự khai `pass: true`**: chỉ chấp nhận object có đúng 1 khóa `"moves"`, mọi khóa thừa hoặc thiếu `"moves"` đều bị FAIL.
- **Chặn `bool` cho `max_steps`**: kiểm tra `type(max_steps) is not int` vì trong Python `isinstance(True, int)` là `True`.
- **Hỗ trợ UTF-8 BOM trên Windows**: `--output-file` đọc bằng `encoding="utf-8-sig"` để tránh lỗi `invalid_json` khi file được tạo bằng PowerShell `Set-Content -Encoding utf8`.

## 4. Giới hạn

- Verifier chỉ kiểm tra tính hợp lệ của định dạng JSON và mô phỏng đường đi trên lưới; **không** đánh giá lập luận, chuỗi suy nghĩ hay mức độ tối ưu (độ dài đường đi) của model.

## 5. Ghi chú công cụ hỗ trợ

- Đã sử dụng AI coding assistant để hỗ trợ viết `submission/verifier.py`, bộ ca thử `submission/tests/verifier_cases.jsonl`, unit test `submission/tests/test_verifier.py` và tài liệu này.
