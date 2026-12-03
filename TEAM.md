# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm: `TSN`
- Lớp: `L3A` 
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): https://github.com/SonLNH19/K5-L3A-Track3-DAY19-TSN-SyntheticDatasetLab
- Task nhóm chọn: Tìm đường giao hàng trên lưới 5×5 trong tối đa 16 bước.

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Lê Nguyễn Hoàng Sơn | 2A202603686 | Environment và verifier |
|   2 | Vũ Thành Toàn | 2A202603654 | Huấn luyện model và sinh đường đi |
|   3 | Phạm Văn Nam | 2A202603681 | Dataset, lọc và README |

## Cá nhân

Mỗi thành viên bổ sung phần đóng góp thực tế và bằng chứng của mình vào mục tương ứng. Bảng thành viên ghi phân công theo thứ tự bàn giao.

## LeNguyenHoangSon-2A202603686

### Phần việc phụ trách

Phần 1. Tạo bản đồ lưới 5×5 theo seed, định nghĩa thao tác di chuyển, tìm đường tham chiếu bằng BFS và xây dựng verifier trong `bai_nop/environment.py`.

### Đóng góp cụ thể

Verifier phát lại từng bước từ ô xuất phát và kiểm tra ký tự, biên, tường, giới hạn 16 bước và thời điểm tới đích. Ca `DDDDRRRR` PASS trên bản đồ seed 0 và FAIL trên seed 1 vì đụng tường ở bước 2. Ca `DDDDRRRRUD` bị loại vì đi tiếp sau lần đầu tới đích ở bước 8.

Có sử dụng trợ lý AI để kiểm thử và tài liệu.

### Bằng chứng

Commit `c9059ba` trên nhánh [LENGUYENHOANGSON](https://github.com/SonLNH19/K5-L3A-Track3-DAY19-TSN-SyntheticDatasetLab/tree/LENGUYENHOANGSON) có mã environment, ghi chú bàn giao và test chạy độc lập. Từ thư mục gốc của nhánh, chạy:

```powershell
python -B -m unittest discover -s bai_nop -p test_environment.py -v
```

Nhánh bàn giao chạy đạt 3 test. Bản lab tích hợp chạy trên máy thành viên đạt 5 test. Lệnh `python -B dataset.py audit` từ `bai_nop/` của bản tích hợp đếm lại được 96 lượt sinh, 59 mẫu giữ và 37 mẫu loại.

## VuThanhToan-2A202603654

### Phần việc phụ trách

Phần 2. Dùng environment bàn giao để huấn luyện model và sinh đường đi trong `bai_nop/model.py`, đo pass rate bằng `bai_nop/measure.py`.

### Đóng góp cụ thể

`train()` phát lại đường BFS tham chiếu trên 200 bản đồ seed 0–199 và đếm bước đi theo trạng thái (vị trí, lối ra), trong đó lối ra là các hướng còn đi được tại ô đó. Kết quả là 117 trạng thái. Hàm trả về số đếm cùng tập bản đồ huấn luyện để phần dataset loại bản đồ đã thấy. `rollout(board, counts, seed)` lấy mẫu từng bước bằng `Random(seed)` riêng, cộng làm mượt `ALPHA = 0.5` cho cả bốn hướng, và dừng khi tới đích, đủ 16 bước hoặc ngay sau bước đụng tường. Cùng bản đồ, số đếm và seed luôn cho cùng đường đi.

Đo trên 200 bản đồ seed 1000–1199 (không trùng bản đồ huấn luyện), 8 lượt mỗi bản đồ, seed lượt `board_seed * 1000 + i`:

| Cấu hình | Pass rate | Task có cả PASS lẫn FAIL |
| --- | --: | --: |
| `ALPHA = 0` | 0.69 | 47% |
| `ALPHA = 0.5` (dùng) | 0.50 | 79% |
| `ALPHA = 2` | 0.25 | 65% |
| Không có số đếm | 0.00 | 0% |

Giới hạn: 200 seed huấn luyện chỉ cho 197 bản đồ khác nhau vì `reset` sinh trùng. Đường tham chiếu BFS ưu tiên hướng theo thứ tự `U, D, L, R` nên số đếm nghiêng về "xuống trước". Rollout dừng tại đích nên không sinh lỗi `moves after delivery`.

Có sử dụng trợ lý AI để soạn mã, đo và tài liệu.

### Bằng chứng

Commit `d0cf17a` trên nhánh [VuThanhToan_2A202603654](https://github.com/SonLNH19/K5-L3A-Track3-DAY19-TSN-SyntheticDatasetLab/tree/VuThanhToan_2A202603654), đã merge vào `main` qua PR #2. Từ thư mục gốc, chạy:

```powershell
python -B bai_nop/measure.py --alphas 0 0.5 2
```

Lệnh in lại đúng các số trong bảng trên ở mọi lần chạy.

## PhamVanNam-2A202603681

### Phần việc phụ trách

Phần 2. Tạo dataset, chấm và lọc bằng verifier, ghi lý do loại trong `bai_nop/dataset.py`, rồi ghi kết quả và giới hạn trong `bai_nop/README.md`.

### Đóng góp cụ thể và bằng chứng

`dataset.py` chọn 12 bản đồ đo chưa gặp trong huấn luyện, sinh 8 lượt mỗi bản đồ, chấm bằng verifier và loại các đường PASS trùng trên cùng bản đồ. Nhật ký lưu cả mẫu loại cùng lý do; audit đọc lại và kiểm tra kết quả chấm và phân hoạch. Lần chạy thực tế có 96 lượt, 49 PASS trước lọc, 36 mẫu giữ và 60 mẫu loại (47 FAIL, 13 PASS trùng). Xem `bai_nop/README.md` để biết cấu hình, giới hạn và lệnh chạy lại.

Có sử dụng trợ lý AI để viết mã, kiểm thử và tài liệu.

