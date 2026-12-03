# Environment Lab 19

Lưới giao hàng 5×5 có điểm xuất phát ở góc trên trái và đích ở góc dưới phải. `reset(seed)` tạo bản đồ có đường đi. `step` xử lý bốn hướng. `reference` dùng BFS để tìm đường ngắn nhất. `verify(board, path)` phát lại đường đi và trả kết quả cùng lý do, với giới hạn 16 bước.

Từ thư mục gốc, chạy kiểm thử bằng lệnh sau.

```powershell
python -B -m unittest discover -s bai_nop -p test_environment.py -v
```

`DDDDRRRR` đạt ở seed 0 và bị chặn ở bước 2 trên seed 1. Ca `DDDDRRRRUD` bị loại vì tiếp tục di chuyển sau khi đã tới đích. Test cũng kiểm tra ký tự lạ, bước vượt biên, đường dài đúng 16 bước và chuỗi vượt giới hạn.

Các hàm `reset`, `step` và `reference` dùng để tạo dữ liệu dạy model. Hàm `verify` dùng để chấm từng lượt.

Có sử dụng trợ lý AI để soạn mã, kiểm thử và tài liệu.
