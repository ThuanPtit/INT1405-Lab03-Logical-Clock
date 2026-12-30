"""
logical_clock_simulator.py - Mô phỏng đồng hồ Lamport và Vector Clock.

3 luồng P0, P1, P2 giao tiếp qua 3 hàng đợi an toàn luồng (queue.Queue).
Mỗi luồng chạy 7 sự kiện ngẫu nhiên: LOCAL, SEND, RECV.
Quy tắc:
  - LOCAL : Lamport += 1; Vector[pid] += 1
  - SEND  : Lamport += 1; Vector[pid] += 1; gửi kèm (Lamport, Vector)
  - RECV  : Lamport = max(Lamport, L_msg) + 1
            Vector = max từng thành phần(Vector, V_msg), rồi Vector[pid] += 1
  - Đồng thời: hai vector không cái nào <= cái kia.
"""

import queue
import random
import threading
import time


# ---------------------------------------------------------------------------
# Các hàm thuần cho đồng hồ (dùng chung với deterministic_scenario.py)
# ---------------------------------------------------------------------------
def merge_vectors(local_vector, msg_vector):
    """Hợp nhất 2 vector clock: lấy max theo từng thành phần."""
    if len(local_vector) != len(msg_vector):
        raise ValueError("Hai vector clock phải cùng kích thước")
    return [max(a, b) for a, b in zip(local_vector, msg_vector)]


def is_concurrent(vector_a, vector_b):
    """True nếu hai vector đồng thời (||): không cái nào <= cái kia."""
    if len(vector_a) != len(vector_b):
        raise ValueError("Hai vector clock phải cùng kích thước")
    a_le_b = all(a <= b for a, b in zip(vector_a, vector_b))
    b_le_a = all(b <= a for a, b in zip(vector_a, vector_b))
    return not a_le_b and not b_le_a


def lamport_on_local(clock):
    return clock + 1


def lamport_on_send(clock):
    return clock + 1


def lamport_on_receive(local_clock, msg_clock):
    """Cập nhật Lamport khi nhận tin: max(local, msg) + 1."""
    return max(local_clock, msg_clock) + 1


def vector_on_local(vector, pid):
    result = list(vector)
    result[pid] += 1
    return result


def vector_on_send(vector, pid):
    result = list(vector)
    result[pid] += 1
    return result


def vector_on_receive(local_vector, pid, msg_vector):
    """Cập nhật Vector khi nhận tin: hợp nhất max từng thành phần, rồi tăng bản thân."""
    merged = merge_vectors(local_vector, msg_vector)
    merged[pid] += 1
    return merged


# ---------------------------------------------------------------------------
# Luồng mô phỏng
# ---------------------------------------------------------------------------
class WorkerThread(threading.Thread):
    def __init__(self, pid, in_queue, out_queues):
        super().__init__()
        self.pid = pid
        # Bat buoc su dung message-passing queues de dong bo hoa
        self.in_queue = in_queue
        self.out_queues = out_queues

        # Cung cap bien dem so nguyen cho Lamport clock
        self.lamport_clock = 0
        # Cung cap mang so nguyen kich thuoc 3 cho Vector clock
        self.vector_clock = [0, 0, 0]

    def check_concurrency(self, recv_vector):
        """Danh gia xung dot dong thoi bang toan tu (||)"""
        return is_concurrent(self.vector_clock, recv_vector)

    def format_vector(self, v, spaceless=False):
        """Dinh dang chuoi Vector de in ra dung chuan Output Log Format"""
        if spaceless:
            return f"[{v[0]},{v[1]},{v[2]}]"
        return f"[{v[0]}, {v[1]}, {v[2]}]"

    def run(self):
        # Chay gia lap 7 su kien ngau nhien cho moi tien trinh
        for _ in range(7):
            # Tao do tre ngau nhien de mo phong moi truong phan tan
            time.sleep(random.uniform(0.1, 0.5))

            # Chon ngau nhien 1 trong 3 hanh dong
            event_type = random.choice(['LOCAL', 'SEND', 'RECV'])

            # Tranh deadlock: Neu chon RECV nhung hang doi rong thi chuyen sang LOCAL
            if event_type == 'RECV' and self.in_queue.empty():
                event_type = 'LOCAL'

            if event_type == 'LOCAL':
                # 1. Su kien tinh toan cuc bo (Tang dong ho)
                self.lamport_clock = lamport_on_local(self.lamport_clock)
                self.vector_clock = vector_on_local(self.vector_clock, self.pid)
                print(f"[P{self.pid}] LOCAL EVENT   | Lamport: {self.lamport_clock} | Vector: {self.format_vector(self.vector_clock)}")

            elif event_type == 'SEND':
                # 2. Su kien gui tin nhan
                target_pid = random.choice([i for i in range(3) if i != self.pid])

                self.lamport_clock = lamport_on_send(self.lamport_clock)
                self.vector_clock = vector_on_send(self.vector_clock, self.pid)

                msg = {
                    'sender': self.pid,
                    'lamport': self.lamport_clock,
                    'vector': list(self.vector_clock)
                }
                self.out_queues[target_pid].put(msg)
                print(f"[P{self.pid}] SEND MSG to P{target_pid}| Lamport: {self.lamport_clock} | Vector: {self.format_vector(self.vector_clock)}")

            elif event_type == 'RECV':
                # 3. Su kien nhan tin nhan tu hang doi
                try:
                    msg = self.in_queue.get(timeout=0.1)
                    sender = msg['sender']
                    recv_lamport = msg['lamport']
                    recv_vector = msg['vector']

                    # Tu dong phat hien va ghi log khi co xung dot
                    if self.check_concurrency(recv_vector):
                        v1 = self.format_vector(self.vector_clock, spaceless=True)
                        v2 = self.format_vector(recv_vector, spaceless=True)
                        print(f"[P{self.pid}] CONFLICT DETECTED with P{sender}! Vector {v1} || {v2}")

                    # Cap nhat Lamport: Lay max() va cong them 1
                    self.lamport_clock = lamport_on_receive(self.lamport_clock, recv_lamport)

                    # Cap nhat Vector: hop nhat max tung thanh phan, roi tang ban than 1
                    self.vector_clock = vector_on_receive(self.vector_clock, self.pid, recv_vector)

                    print(f"[P{self.pid}] RECV MSG fr P{sender}| Lamport: {self.lamport_clock} | Vector: {self.format_vector(self.vector_clock)}")
                except queue.Empty:
                    # Hết thời gian chờ: ghi log để sự kiện không biến mất im lặng.
                    print(f"[P{self.pid}] RECV SKIPPED (queue rỗng)| Lamport: {self.lamport_clock} | Vector: {self.format_vector(self.vector_clock)}")


if __name__ == '__main__':
    # Khoi tao 3 queue pipe cho 3 luong
    q0 = queue.Queue()
    q1 = queue.Queue()
    q2 = queue.Queue()
    queues = [q0, q1, q2]

    # Khoi tao 3 tien trinh P0, P1, P2
    p0 = WorkerThread(0, q0, queues)
    p1 = WorkerThread(1, q1, queues)
    p2 = WorkerThread(2, q2, queues)

    print("--- Bat dau mo phong Logical Clock ---")
    p0.start()
    p1.start()
    p2.start()

    p0.join()
    p1.join()
    p2.join()
    print("--- Ket thuc mo phong ---")
