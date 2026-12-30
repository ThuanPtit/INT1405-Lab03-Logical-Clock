# Ảnh minh chứng — LAB 03

Thư mục này đang **trống** (chưa có ảnh thực tế). Chụp trên máy của bạn rồi lưu đúng tên dưới đây.

| Tệp | Cách chụp | Phải thấy gì |
|---|---|---|
| `logical-clock-execution.png` | Trong PowerShell: `python logical_clock_simulator.py`; chụp cửa sổ terminal (khuyến nghị chạy vài lần, chọn lần có `CONFLICT DETECTED`) | Các dòng `[P0] LOCAL EVENT / SEND MSG / RECV MSG` của P0, P1, P2 với `Lamport: ...` và `Vector: [...]`, và ít nhất **một dòng `CONFLICT DETECTED ... Vector [a,b,c] || [x,y,z]`** |
| `deterministic-test.png` | `python deterministic_scenario.py`; chụp phần cuối output | `Tổng số lần nhận tin: 4 | Số lần phát hiện xung đột: 2 (kỳ vọng: 2)` và `[Tất cả assert đều đúng...]` |

## Cách chụp nhanh trên Windows

1. `Win + Shift + S` → chọn vùng → lưu vào thư mục này với tên đúng bảng trên.
2. Lưu ý tiếng Việt: chạy `chcp 65001` trước để chữ hiển thị đúng khi chụp.
3. Sau khi có ảnh: mở `../README.md`, mục 11, thay ghi chú bằng `![mô tả](screenshots/logical-clock-execution.png)` v.v.

Không dùng ảnh từ Internet hoặc ảnh dựng lại từ kết quả không chạy.
