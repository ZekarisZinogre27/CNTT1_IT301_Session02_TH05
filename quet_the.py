"""Nghiệp vụ nhật ký quẹt thẻ ra vào tòa nhà văn phòng Viettel Tower.

Mỗi lượt quẹt là một list: [mã thẻ, giờ quẹt tính bằng phút từ 00:00]. Nhật ký xếp theo thời gian, cũ trước mới sau.
"""
import timeit

SAMPLE_LOGS = [
    ["VT1024", 470], ["VT2048", 475], ["VT1024", 485], ["VT3001", 490],
    ["VT2048", 520], ["VT1024", 720], ["VT3001", 725], ["VT4096", 810],
]

DIGITS = "0123456789"
TIME_ERROR = "Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"
CARD_ERROR = "Mã thẻ phải gồm VT và 4 chữ số"


def make_logs():
    """Có sẵn. Trả về bản sao nhật ký mẫu."""
    return [log[:] for log in SAMPLE_LOGS]


def make_big_logs(n):
    """Có sẵn. Nhật ký giả lập n lượt (xếp theo thời gian) dùng để đo hiệu năng."""
    return [[f"VT{1000 + k % 500}", k * 1440 // n] for k in range(n)]


def to_text(minute):
    """Có sẵn. 485 -> "08:05"."""
    return f"{minute // 60:02d}:{minute % 60:02d}"


def parse_time(text):
    """Đổi "HH:MM" thành số phút từ 00:00. Sai dạng hoặc ngoài 00:00-23:59 báo
    ValueError("Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59")."""
    text = text.strip()
    # đúng 5 ký tự, dấu ':' ở giữa, bốn ký tự còn lại là chữ số
    if len(text) != 5 or text[2] != ":":
        raise ValueError(TIME_ERROR)
    hour_text, minute_text = text[:2], text[3:]
    for ch in hour_text + minute_text:
        if ch not in DIGITS:
            raise ValueError(TIME_ERROR)
    hour = int(hour_text)
    minute = int(minute_text)
    if hour > 23 or minute > 59:
        raise ValueError(TIME_ERROR)
    return hour * 60 + minute


def latest(logs, k):
    """List k lượt gần nhất, mới nhất trước (ít hơn k thì trả tất cả); không làm đổi logs."""
    if k <= 0:
        return []
    # lấy k phần tử cuối rồi đảo ngược: chỉ tốn O(k), logs không đổi
    return logs[-k:][::-1]


def add_swipe(logs, card, time_text):
    """Ghi lượt quẹt vào cuối nhật ký, trả về lượt mới. Lỗi (nhật ký giữ nguyên):
    "Mã thẻ phải gồm VT và 4 chữ số", thông báo của parse_time,
    "Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)"."""
    card = card.strip().upper()
    if len(card) != 6 or not card.startswith("VT"):
        raise ValueError(CARD_ERROR)
    for ch in card[2:]:
        if ch not in DIGITS:
            raise ValueError(CARD_ERROR)
    minute = parse_time(time_text)
    # bằng giờ lượt cuối vẫn hợp lệ, chỉ sớm hơn mới báo lỗi
    if logs and minute < logs[-1][1]:
        raise ValueError(f"Giờ quẹt không được sớm hơn lượt trước ({to_text(logs[-1][1])})")
    swipe = [card, minute]
    logs.append(swipe)
    return swipe


def count_card(logs, card):
    """Số lượt quẹt của một thẻ (không phân biệt hoa thường)."""
    card = card.strip().upper()
    count = 0
    for log in logs:
        if log[0] == card:
            count += 1
    return count


def busiest_hour(logs):
    """(giờ đông nhất 0-23, số lượt trong giờ đó); bằng nhau lấy giờ sớm hơn; nhật ký rỗng trả (None, 0).
    Dùng một list 24 bộ đếm: bộ nhớ phụ không tăng theo số lượt."""
    if not logs:
        return None, 0
    counters = [0] * 24
    for log in logs:
        counters[log[1] // 60] += 1
    best_hour = 0
    for hour in range(1, 24):
        # so sánh chặt: bằng nhau thì giữ giờ sớm hơn
        if counters[hour] > counters[best_hour]:
            best_hour = hour
    return best_hour, counters[best_hour]


def benchmark(sizes, number=10):
    """Đo bằng timeit trên make_big_logs(n) với từng n trong sizes. Trả về list bộ
    (n, ms một lần count_card(logs, "VT1000"), ms một lần busiest_hour(logs))."""
    rows = []
    for n in sizes:
        # tạo nhật ký ngoài đoạn đo để chỉ đo thao tác tra cứu
        logs = make_big_logs(n)
        count_ms = timeit.timeit(lambda: count_card(logs, "VT1000"), number=number) / number * 1000
        busiest_ms = timeit.timeit(lambda: busiest_hour(logs), number=number) / number * 1000
        rows.append((n, count_ms, busiest_ms))
    return rows