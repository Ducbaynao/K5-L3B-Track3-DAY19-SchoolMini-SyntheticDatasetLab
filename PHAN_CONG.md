# Phân công LAB 19 — Đức và Quân

- **Đức:** Phạm Lý Ngọc Đức — MSSV: `2A202603991`.
- **Quân:** Họ tên đầy đủ và MSSV sẽ được bổ sung trong `TEAM.md`.

## Đề tài

**Sinh và lọc lời giải tìm đường trên bản đồ lưới.**

Cho lưới có điểm bắt đầu `S`, đích `G`, ô trống `.` và vật cản `#`. Model trả về chuỗi bước `U/D/L/R`. Verifier mô phỏng từng bước và chỉ trả PASS khi đường đi hợp lệ, không ra ngoài lưới, không xuyên vật cản và kết thúc tại đích. Không yêu cầu đường ngắn nhất.

Sinh bản đồ theo seed và dùng BFS kiểm tra có đường đi trước khi giao cho model. Không đưa lời giải BFS vào prompt.

## Phân chia công việc

| Thành viên | Công việc chính | File bàn giao dự kiến |
|---|---|---|
| **Đức** | Viết environment sinh bản đồ; BFS kiểm tra khả thi; verifier; kiểm tra các ca thử lừa | `environment.py`, `verifier.py`, `tests/verifier_cases.jsonl` |
| **Quân** | Viết prompt và phần gọi model; lưu output; chấm/lọc; thống kê; viết README bài làm | `generate.py`, `evaluate.py`, `data/`, `submission/README.md` |
| **Cả hai** | Thống nhất giao diện; tích hợp; chạy lại bài; điền thông tin và đóng góp cá nhân trong `TEAM.md` | Bản nộp hoàn chỉnh |

Các đường dẫn trong bảng là dự kiến, chưa phải sản phẩm đã hoàn thành. Có thể đặt code và dữ liệu trong thư mục `submission/` để tách khỏi tài liệu đề bài.

## Thống nhất trong 10 phút đầu

- Dùng Python và chọn model/cách gọi model mà nhóm có thể chạy ngay.
- Input một task: `task_id`, `seed`, `grid`.
- Lưới là danh sách các chuỗi có cùng chiều dài, có đúng một `S` và một `G`.
- Quy ước: `U` lên, `D` xuống, `L` trái, `R` phải; mỗi bước đi một ô.
- Output yêu cầu từ model: JSON dạng `{"moves":"RRDD"}`.
- Verifier trả kết quả dạng `{"pass":false,"reason":"hit_wall"}`.
- Quy định rõ cách đọc JSON, giới hạn số bước và cách xử lý output sai định dạng; đưa các quy định này vào prompt.
- Lưu output nguyên bản trước khi đọc hoặc chuẩn hóa để có thể chấm lại.

## Kế hoạch 105 phút

| Thời gian | Đức | Quân |
|---|---|---|
| **0–10 phút** | Cùng chốt luật, định dạng dữ liệu, giao diện hàm và model sử dụng | Cùng chốt luật, định dạng dữ liệu, giao diện hàm và model sử dụng |
| **10–35 phút** | Viết sinh bản đồ, BFS và verifier | Viết prompt, gọi model và lưu output |
| **35–50 phút** | Kiểm tra verifier và lưu các ca thử lừa | Chạy thử 5–10 bản đồ, phối hợp sửa lỗi tích hợp |
| **50–75 phút** | Hỗ trợ điều chỉnh độ khó nếu toàn PASS hoặc toàn FAIL | Chạy chính thức, chấm và lọc dữ liệu |
| **75–95 phút** | Kiểm tra mẫu PASS/FAIL, ghi bằng chứng thử lừa và giới hạn verifier | Thống kê số liệu, viết README và hướng dẫn chạy |
| **95–105 phút** | Cùng chấm lại output đã lưu, điền TEAM và kiểm tra bản nộp | Cùng chấm lại output đã lưu, điền TEAM và kiểm tra bản nộp |

## Checklist của Đức

- [ ] Sinh bản đồ có seed và kiểm tra cấu trúc lưới hợp lệ.
- [ ] Dùng BFS xác nhận mỗi task có lời giải.
- [ ] Verifier kiểm tra định dạng output, ký tự bước đi và giới hạn số bước.
- [ ] Verifier kiểm tra từng bước: không ra ngoài lưới, không xuyên vật cản.
- [ ] Chỉ PASS khi trạng thái cuối ở đích; không tin model tự khai đã thành công.
- [ ] Kiểm tra lời giải hợp lệ được PASS và lời giải sai bị FAIL với lý do rõ ràng.
- [ ] Thử output rỗng, JSON lỗi, ký tự lạ, đường xuyên tường, ra ngoài lưới và dừng sai đích.
- [ ] Lưu kết quả thử lừa; ghi cách vá nếu phát hiện lỗ hổng.
- [ ] Gửi Quân mô tả verifier và bằng chứng để đưa vào README.

## Checklist của Quân

- [ ] Prompt mô tả đầy đủ luật và định dạng output.
- [ ] Lưu `task_id`, lưới, seed, prompt, model, cấu hình sinh, mã lượt chạy và output nguyên bản.
- [ ] Chạy thử trước khi chạy chính thức; báo Đức nếu cần điều chỉnh độ khó.
- [ ] Mục tiêu tham khảo: 10–20 bản đồ × 3 lượt; không phải quota của đề.
- [ ] Lưu dữ liệu gốc, mẫu PASS và mẫu FAIL kèm lý do.
- [ ] Ghi riêng lỗi gọi model; không tính lỗi API thành một output model bị verifier đánh FAIL.
- [ ] Tính số lượt gọi, số output nhận được, số PASS, số FAIL và số lỗi gọi model.
- [ ] Tỷ lệ PASS = số PASS / số output đã chấm; ghi rõ mẫu số.
- [ ] Viết lệnh chấm lại output đã lưu, không cần gọi model lại.
- [ ] Viết README khoảng một trang: đề tài, cách chạy, model/cấu hình, verifier, số liệu, ca thử lừa và giới hạn.

## Checklist chung trước khi nộp

- [ ] Có code environment, verifier, sinh dữ liệu và chấm/lọc.
- [ ] Có dataset được giữ và vài mẫu bị loại kèm lý do.
- [ ] Chấm lại output đã lưu cho đúng số PASS/FAIL trong README.
- [ ] Ghi rõ dữ liệu chưa bao phủ gì và phần nào chưa chạy.
- [ ] Nếu dùng AI coding assistant để làm bài, ghi một dòng trong README và phần đóng góp cá nhân.
- [ ] Điền tên nhóm, lớp, nơi nộp, họ tên đầy đủ và MSSV trong `TEAM.md`.
- [ ] Mỗi người tự ghi đóng góp cá nhân cùng đường dẫn file hoặc commit làm bằng chứng.

Ưu tiên verifier đúng, bằng chứng thử lừa và số liệu trung thực. Lab không bắt buộc train model hoặc có dataset lớn.
