# Lab 19 · Dataset đường giao hàng

Lưới 5×5 bắt đầu ở góc trên trái, đích ở góc dưới phải; tường là `#`, ô trống là `.`. Model đếm bước từ đường BFS trên seed 0–199; đây là model lấy mẫu thống kê, không phải LLM. Verifier phát lại từng hướng, kiểm tra biên, tường, ký tự, giới hạn 16 bước và không cho đi tiếp sau khi đến đích.

Chọn seed 1000–1011, loại bản đồ trùng trong tập đo hoặc đã gặp khi huấn luyện: còn 12 bản đồ, không loại bản đồ nào. Mỗi bản đồ chạy 8 lần với seed `board_seed * 1000 + i`. `runs.jsonl` lưu bản đồ, seed, đường đi và kết quả chấm. Giữ lần PASS đầu tiên của mỗi cặp (nội dung bản đồ, đường đi); FAIL và PASS trùng nằm trong `rejected.jsonl` kèm lý do. `kept.jsonl` chứa các mẫu giữ.

Lần chạy thực tế: **96 lượt, 49 PASS trước lọc, 47 FAIL, 36 giữ, 60 loại** (47 FAIL và 13 PASS trùng). Mọi FAIL trong lần này là đụng tường hoặc ra ngoài. Audit phát lại verifier và so sánh hai tập lọc với nhật ký; số này không phải số trong biểu đồ mô phỏng. Số liệu cũ trong phần bằng chứng của Sơn tại TEAM.md mô tả một bản tích hợp khác, không phải dataset ở đây.

Ví dụ thử verifier trên cùng bản đồ seed 0: `DDDDRRRR` PASS (`delivered`), còn `DDDDRRRRUD` FAIL (`moves after delivery at 8`), dù đã chạm đích. Chuỗi `PASS` cũng bị từ chối vì ký tự không hợp lệ. Xem `test_environment.py` để kiểm lại các trường hợp và lý do cụ thể.

Chạy từ thư mục gốc bằng Python 3, chỉ cần thư viện chuẩn:

```powershell
python -B .\bai_nop\dataset.py generate
python -B .\bai_nop\dataset.py audit
python -B -m unittest discover -s bai_nop -v
```

`generate` ghi lại ba file dataset rồi tự audit. Dữ liệu chỉ gồm 12 lưới tổng hợp và 8 lượt mỗi lưới, chưa chứng minh khả năng tổng quát hay chất lượng trên bài toán thực. BFS thiên về thứ tự hướng cố định; rollout dừng sau va chạm hoặc tới đích nên không sinh mọi loại lỗi verifier. Dataset đo không được dùng làm dữ liệu huấn luyện trong thí nghiệm này.

Có sử dụng trợ lý AI để viết mã, kiểm thử và tài liệu.
