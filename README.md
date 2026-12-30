# LAB 03 — Logical Clock Simulator (Lamport Clock + Vector Clock)

## 1. Thông tin trường, khoa và sinh viên

- **Khoa:** Công nghệ Thông tin 2
- **Trường:** Học viện Công nghệ Bưu chính Viễn thông – Phân viện Thành phố Hồ Chí Minh
- **Mã sinh viên:** N23DCCN059
- **Họ và tên:** Lê Bá Thuần
- **Email:** n23dccn059@student.ptithcm.edu.vn

## 2. Thông tin học phần

- **Mã học phần:** INT1405
- **Tên học phần:** Hệ thống Phân tán (Distributed Systems)

## 3. Bài giảng

Lecture 03 – Time, Physical Clocks, and Clock Synchronization.

## 4. Chương sách

Tanenbaum & van Steen – Chương về Thời gian và Đồng bộ hóa (Time and Synchronization).

> **Ghi chú:** nguồn slide hiện chưa xác định số chương sách cụ thể, vì vậy **không tự đặt số chương**.

## 5. Chủ đề kiến thức

Lamport Clock, Vector Clock và phát hiện xung đột sự kiện đồng thời (concurrent events).

## 6. Mô tả bài tập được giao

Xây dựng chương trình mô phỏng ba tiến trình đồng thời P0, P1, P2 giao tiếp thông qua Thread-safe Queues.

Triển khai:

- **Lamport Clock:** cập nhật đồng hồ khi có sự kiện nội bộ, gửi và nhận thông điệp.
- **Vector Clock:** sử dụng mảng số nguyên kích thước 3 và hợp nhất bằng phép max từng thành phần.
- **Phát hiện các sự kiện đồng thời** (Concurrent Events).
- Ghi log quá trình cập nhật đồng hồ và các xung đột.

**Sản phẩm cần nộp:** mã nguồn có thể thực thi; nhật ký thực thi sự kiện thể hiện Lamport/Vector Clock và các xung đột.

**Rubric:**

- Lamport Clock Update Mechanics: 25%.
- Vector Clock Merge Logic: 35%.
- Concurrency Conflict Detection: 20%.
- Code Quality & Logging Transparency: 20%.

## 7. Mục tiêu bài tập

- Mô phỏng 3 tiến trình độc lập (3 worker thread), giao tiếp **chỉ** qua `queue.Queue` (không chia sẻ biến đồng hồ).
- Cài đặt đúng công thức cập nhật Lamport (`max(L, L_msg) + 1` khi nhận) và Vector Clock (hợp nhất max từng thành phần rồi tăng phần tử của bản thân).
- Phát hiện quan hệ đồng thời (||) bằng vector clock: hai vector không cái nào ≤ cái kia.
- Có log quan sát được và một kịch bản cố định có `assert` để chứng minh thuật toán đúng.

## 8. Công nghệ sử dụng

| Thành phần | Công nghệ                                                  |
| ---------- | ---------------------------------------------------------- |
| Ngôn ngữ   | Python 3 (đã kiểm thử Python 3.11.16)                      |
| Thư viện   | Chỉ thư viện chuẩn: `threading`, `queue`, `random`, `time` |

**Kiến trúc mô phỏng:**

```
        q0                q1                q2
   ┌─────────┐       ┌─────────┐       ┌─────────┐
   │   P0    │◀─────▶│   P1    │◀─────▶│   P2    │
   │ Lamport │       │ Lamport │       │ Lamport │
   │ Vector  │       │ Vector  │       │ Vector  │
   └─────────┘       └─────────┘       └─────────┘
```

- 3 queue đóng vai kênh truyền: `P_i` ghi vào `q_j` để gửi cho `P_j`, chỉ đọc `q_i` của mình.
- Mỗi luồng chạy **7 sự kiện** ngẫu nhiên `LOCAL` / `SEND` / `RECV`; nếu chọn RECV mà queue rỗng thì chuyển thành LOCAL để tránh deadlock (nếu `get(timeout=...)` hết hạn, luồng in `RECV SKIPPED` thay vì bỏ qua im lặng).
- Mỗi luồng giữ `lamport_clock` (int) và `vector_clock[3]`.

**Quy tắc cập nhật:**

| Sự kiện | Lamport                      | Vector                                               |
| ------- | ---------------------------- | ---------------------------------------------------- |
| LOCAL   | `L += 1`                     | `V[i] += 1`                                          |
| SEND    | `L += 1`, gửi kèm `L` và `V` | `V[i] += 1`                                          |
| RECV    | `L = max(L, L_msg) + 1`      | `V = max từng thành phần(V, V_msg)`, rồi `V[i] += 1` |

**Phát hiện đồng thời:** nhận vector `V_msg`, nếu cả `V_local ≤ V_msg` và `V_local ≥ V_msg` đều **sai** thì hai sự kiện là concurrent → in `CONFLICT DETECTED ... Vector [a,b,c] || [x,y,z]`.

## 9. Hướng dẫn cài đặt môi trường

1. Cài Python 3; kiểm tra `python --version`.
2. Không cần cài gói nào (không dùng thư viện ngoài).
3. Nếu muốn dùng venv môn:

   ```powershell
   cd D:\HocPhan_2026-2027\CacHeThongPhanTan
   .\.venv\Scripts\Activate.ps1
   ```

## 10. Hướng dẫn thực thi chương trình

Tất cả lệnh chạy trong `lab3_clock_logic` (PowerShell):

```powershell
cd D:\HocPhan_2026-2027\CacHeThongPhanTan\baiTap\lab3_clock_logic

# 1) Mô phỏng 3 tiến trình ngẫu nhiên (in log + ghi trace_output.log)
python logical_clock_simulator.py

# 2) Kịch bản cố định (luôn có 2 xung đột, có assert) -> deterministic_output.log
python deterministic_scenario.py
```

- Chạy nhanh: nhấp đúp `run_test.bat` (chạy lần lượt cả hai script).
- Nên chạy `logical_clock_simulator.py` vài lần để thấy số dòng `CONFLICT DETECTED` thay đổi (lịch chạy ngẫu nhiên).

**Kết quả mong đợi khi thành công:**

- `logical_clock_simulator.py`: bắt đầu bằng `--- Bat dau mo phong Logical Clock ---`, mỗi tiến trình in 7 dòng log dạng `[P1] LOCAL EVENT | Lamport: 2 | Vector: [0, 1, 0]` / `SEND MSG to P2| ...` / `RECV MSG fr P0| ...`; có thể xuất hiện dòng `CONFLICT DETECTED with P2! Vector [2,1,0] || [0,0,2]`; kết thúc `--- Ket thuc mo phong ---`. Tổng số dòng sự kiện = 21 (3 tiến trình × 7).
- `deterministic_scenario.py`: in `[Tất cả assert đều đúng. Kết quả lặp lại được mỗi lần chạy.]`, `Tổng số lần nhận tin: 4 | Số lần phát hiện xung đột: 2 (kỳ vọng: 2)`, `[HOÀN TẤT] Đã lưu log vào deterministic_output.log`.

**Lỗi thường gặp:**

| Triệu chứng                                                   | Cách xử lý                                                                                    |
| ------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| `UnicodeEncodeError` khi in tiếng Việt                        | Trong PowerShell: `chcp 65001` rồi chạy lại, hoặc `$env:PYTHONIOENCODING="utf-8"`             |
| Chạy `deterministic_scenario.py` từ thư mục khác → import lỗi | Phải `cd` vào `lab3_clock_logic` trước                                                        |
| Số dòng CONFLICT khác nhau mỗi lần                            | Bình thường — lịch chạy ngẫu nhiên; dùng `deterministic_scenario.py` để có minh chứng cố định |
