# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): `DucQuan`
- Lớp: `L3B`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): `https://github.com/Ducbaynao/K5-L3B-Track3-DAY19-SchoolMini-SyntheticDatasetLab`
- Task nhóm chọn: Sinh và lọc lời giải tìm đường trên bản đồ lưới 2D (`S`, `G`, `.`, `#`, bước đi `U/D/L/R`)

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Nguyễn Anh Quân | 2A202603892 | Dataset, prompt, sinh dữ liệu, chấm/lọc và README |
|   2 | *(Đức tự điền họ tên đầy đủ)* | *(MSSV)* | Environment, BFS khả thi, verifier và ca thử lừa |
|   3 |           |      |     |

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## NguyenAnhQuan-2A202603892

### Phần việc phụ trách

Phần 2 (sinh dữ liệu, chấm/lọc, thống kê và README): `submission/adapter.py`, `submission/generate.py`, `submission/evaluate.py`, `submission/data/`, `submission/tests/test_pipeline.py`, `submission/README.md`.

### Đóng góp cụ thể

- Thiết kế prompt kèm chỉ số hàng/cột và tọa độ `S`/`G` (tuyệt đối không đưa lời giải BFS vào prompt), ép format JSON `{"moves": "..."}`.
- Chạy hiệu chỉnh độ khó từ pilot (`7×7` `0.28` → `0/15` PASS; `5×5` `0.22` → `8/15` PASS) trước khi chạy bộ chính thức `15` bản đồ × `3` lượt = `45` lượt gọi `gemini-3.1-flash-lite` (`temperature = 0.7`, `seed 3000..3014`), lưu đủ `raw_output` nguyên bản và tách riêng lỗi API (`api_errors`).
- Viết `evaluate.py` chấm lại 100% offline qua `submission/verifier.py` của Đức: thu được `45` output hợp lệ đem chấm (`0` lỗi API), **`8` PASS (`17.78%`)**, **`37` FAIL** (`hit_wall`: 27, `out_of_bounds`: 5, `did_not_reach_goal`: 5), xuất `accepted.jsonl`, `rejected.jsonl`, `summary.json`.
- Đã sử dụng trợ lý lập trình AI hỗ trợ viết pipeline Python, unit test và rà soát tài liệu; mọi số liệu đều chạy trực tiếp và kiểm chứng lại được.

### Bằng chứng

- Code & dữ liệu: `submission/generate.py`, `submission/evaluate.py`, `submission/adapter.py`, `submission/data/raw_runs.jsonl`, `submission/data/accepted.jsonl`, `submission/data/rejected.jsonl`, `submission/data/summary.json`, `submission/README.md`.
- Lệnh chấm lại offline không cần API key (tái hiện nguyên vẹn `8/45` PASS, `37/45` FAIL): `python submission/evaluate.py --input submission/data/raw_runs.jsonl`.
- Kiểm thử tự động toàn bộ: `python -m unittest discover -s submission/tests -v`.
- Phần chưa thực hiện: chưa chạy thử trên lưới kích thước lớn (`>= 7×7`) với model reasoning mạnh hơn và chưa fine-tune model trên `accepted.jsonl`.

## Duc-MSSV

### Phần việc phụ trách

*(Đức tự điền dựa trên `submission/environment.py`, `submission/verifier.py`, `submission/VERIFIER_NOTES.md`, `submission/tests/`)*

### Đóng góp cụ thể

*(Đức tự điền)*

### Bằng chứng

*(Đức tự điền)*
