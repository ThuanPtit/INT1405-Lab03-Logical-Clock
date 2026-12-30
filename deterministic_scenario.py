"""deterministic_scenario.py - Kịch bản cố định kiểm chứng Lamport + Vector Clock.

Khác với logical_clock_simulator.py (3 luồng chạy ngẫu nhiên), script này dùng
lịch sự kiện cố định nên LUÔN tạo ra xung đột đồng thời và luôn có cùng kết quả.
Mọi phép cập nhật dùng chung hàm với simulator (logical_clock_simulator.py).

Chạy: python deterministic_scenario.py
In nhật ký ra console và lưu vào deterministic_output.log (UTF-8).
Có assert kiểm tra từng bước; nếu sai, chương trình dừng với lỗi.
"""

from __future__ import annotations

import sys
from typing import Any, Dict, List, TextIO

from logical_clock_simulator import (
    is_concurrent,
    lamport_on_local,
    lamport_on_receive,
    lamport_on_send,
    merge_vectors,
    vector_on_local,
    vector_on_receive,
    vector_on_send,
)


class Tee:
    """Ghi đồng thời ra console và file log."""

    def __init__(self, *streams: TextIO) -> None:
        self.streams = streams

    def write(self, data: str) -> int:
        for stream in self.streams:
            stream.write(data)
        return len(data)

    def flush(self) -> None:
        for stream in self.streams:
            stream.flush()


class Process:
    """Một tiến trình mô phỏng với đồng hồ Lamport và Vector kích thước 3."""

    def __init__(self, pid: int) -> None:
        self.pid = pid
        self.name = f"P{pid}"
        self.lamport = 0
        self.vector = [0, 0, 0]
        self.send_log: List[Dict[str, Any]] = []
        self.receive_conflicts: List[bool] = []

    def _fmt_vector(self, vector: List[int], spaces: bool = True) -> str:
        return "[" + (", " if spaces else ",").join(str(x) for x in vector) + "]"

    def local(self, note: str = "") -> None:
        self.lamport = lamport_on_local(self.lamport)
        self.vector = vector_on_local(self.vector, self.pid)
        suffix = f"  # {note}" if note else ""
        print(f"[{self.name}] LOCAL EVENT   | Lamport: {self.lamport} | "
              f"Vector: {self._fmt_vector(self.vector)}{suffix}")

    def send(self, target_pid: int, note: str = "") -> Dict[str, Any]:
        self.lamport = lamport_on_send(self.lamport)
        self.vector = vector_on_send(self.vector, self.pid)
        msg = {"sender": self.pid, "lamport": self.lamport, "vector": list(self.vector)}
        self.send_log.append(msg)
        suffix = f"  # {note}" if note else ""
        print(f"[{self.name}] SEND MSG to P{target_pid}| Lamport: {self.lamport} | "
              f"Vector: {self._fmt_vector(self.vector)}{suffix}")
        return msg

    def receive(self, msg: Dict[str, Any], note: str = "") -> bool:
        sender = msg["sender"]
        received_vector = list(msg["vector"])
        conflict = is_concurrent(self.vector, received_vector)
        self.receive_conflicts.append(conflict)
        if conflict:
            print(f"[{self.name}] CONFLICT DETECTED with P{sender}! "
                  f"Vector {self._fmt_vector(self.vector, spaces=False)} || "
                  f"{self._fmt_vector(received_vector, spaces=False)}")
        self.lamport = lamport_on_receive(self.lamport, msg["lamport"])
        self.vector = vector_on_receive(self.vector, self.pid, received_vector)
        suffix = f"  # {note}" if note else ""
        print(f"[{self.name}] RECV MSG fr P{sender}| Lamport: {self.lamport} | "
              f"Vector: {self._fmt_vector(self.vector)}{suffix}")
        return conflict


def check_pure_functions() -> None:
    print("\n--- Kiểm tra hàm thuần ---")
    merged = merge_vectors([3, 1, 0], [1, 4, 2])
    assert merged == [3, 4, 2], merged
    print(f"merge_vectors([3,1,0], [1,4,2]) = {merged}  (max từng thành phần)")

    assert is_concurrent([1, 2, 0], [2, 1, 0]) is True
    assert is_concurrent([1, 2, 0], [2, 3, 0]) is False
    assert is_concurrent([2, 3, 0], [1, 2, 0]) is False
    print("is_concurrent([1,2,0], [2,1,0]) = True   (đồng thời)")
    print("is_concurrent([1,2,0], [2,3,0]) = False  ([1,2,0] nhân quả trước [2,3,0])")

    assert lamport_on_receive(4, 9) == 10
    print("lamport_on_receive(4, 9) = max(4, 9) + 1 = 10")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    log_file = open("deterministic_output.log", "w", encoding="utf-8")
    original = sys.stdout
    sys.stdout = Tee(original, log_file)

    try:
        print("=" * 78)
        print("  LAB 03 - KỊCH BẢN CỐ ĐỊNH: LAMPORT CLOCK + VECTOR CLOCK (P0, P1, P2)")
        print("=" * 78)
        print("Mỗi tiến trình giữ Lamport (số nguyên) và Vector [p0, p1, p2].")
        print("Quy tắc: LOCAL/SEND tăng bản thân; RECV lấy max rồi tăng bản thân.")

        check_pure_functions()

        p0, p1, p2 = Process(0), Process(1), Process(2)

        print("\n--- Giai đoạn 1: Ba sự kiện cục bộ đồng thời (chưa ai biết ai) ---")
        p0.local("sự kiện A0")
        assert p0.lamport == 1 and p0.vector == [1, 0, 0]
        p1.local("sự kiện B0")
        assert p1.lamport == 1 and p1.vector == [0, 1, 0]
        p2.local("sự kiện C0")
        assert p2.lamport == 1 and p2.vector == [0, 0, 1]

        print("\n--- Giai đoạn 2: P0 và P2 cùng gửi cho P1; P1 nhận lần lượt ---")
        msg_p0 = p0.send(1, "sau A0")
        assert p0.lamport == 2 and p0.vector == [2, 0, 0]
        msg_p2 = p2.send(1, "sau C0")
        assert p2.lamport == 2 and p2.vector == [0, 0, 2]

        conflict_1 = p1.receive(msg_p0, "B0 và A0 đồng thời")
        assert conflict_1 is True
        assert p1.lamport == max(1, 2) + 1 == 3
        assert p1.vector == [2, 2, 0], p1.vector

        conflict_2 = p1.receive(msg_p2, "C0 đồng thời với chuỗi A0 -> P1")
        assert conflict_2 is True
        assert p1.lamport == max(3, 2) + 1 == 4
        assert p1.vector == [2, 3, 2], p1.vector

        print("\n--- Giai đoạn 3: P1 gửi cho P0 (P0 đã biết A0 của mình) ---")
        msg_p1 = p1.send(0, "mang cả A0, B0, C0")
        assert p1.lamport == 5 and p1.vector == [2, 4, 2]
        conflict_3 = p0.receive(msg_p1, "P0 nhận tin nhân quả, KHÔNG xung đột")
        assert conflict_3 is False
        assert p0.lamport == max(2, 5) + 1 == 6
        assert p0.vector == [3, 4, 2], p0.vector

        print("\n--- Giai đoạn 4: P0 gửi tiếp cho P2 (đã mang thông tin P1) ---")
        msg_p0b = p0.send(2, "mang A0, B0, C0, P0")
        assert p0.lamport == 7 and p0.vector == [4, 4, 2]
        conflict_4 = p2.receive(msg_p0b, "P2 thấy chuỗi nhân quả, KHÔNG xung đột")
        assert conflict_4 is False
        assert p2.lamport == max(2, 7) + 1 == 8
        assert p2.vector == [4, 4, 3], p2.vector

        print("\n--- Kết quả cuối ---")
        print(f"P0: Lamport={p0.lamport} Vector={p0.vector}")
        print(f"P1: Lamport={p1.lamport} Vector={p1.vector}")
        print(f"P2: Lamport={p2.lamport} Vector={p2.vector}")

        total_conflicts = sum(len(p.receive_conflicts) for p in (p0, p1, p2))
        detected = sum(1 for p in (p0, p1, p2) for c in p.receive_conflicts if c)
        assert total_conflicts == 4 and detected == 2
        print(f"\nTổng số lần nhận tin: {total_conflicts} | Số lần phát hiện xung đột: {detected} "
              f"(kỳ vọng: 2)")
        print("Xung đột xảy ra ở 2 lần P1 nhận tin từ P0 và P2 (các nhánh chưa biết nhau).")
        print("Hai lần P0 và P2 nhận tin sau đó là quan hệ nhân quả, không xung đột.")
        print("\n[Tất cả assert đều đúng. Kết quả lặp lại được mỗi lần chạy.]")
        print("[HOÀN TẤT] Đã lưu log vào deterministic_output.log")
        return 0
    finally:
        sys.stdout.flush()
        sys.stdout = original
        log_file.close()


if __name__ == "__main__":
    raise SystemExit(main())
