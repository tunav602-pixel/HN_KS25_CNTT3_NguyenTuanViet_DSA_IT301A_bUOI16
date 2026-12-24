"""Tìm và giữ chỗ vé xe khách theo tuyến cho Vexere, hai giải pháp cùng giao diện."""
import random
import timeit


def route_key(origin, dest):
    """Có sẵn. Khóa tuyến: tên điểm bỏ khoảng trắng hai đầu, chữ thường."""
    return (origin.strip().lower(), dest.strip().lower())


class SearchV1:
    """Giải pháp 1. Lỗi: "Không có chuyến <MÃ>", "Chuyến <MÃ> chỉ còn <k> chỗ", "Số vé phải từ 1 đến 5"."""

    def __init__(self, trips):
        self._trips = [[t[0], route_key(t[1], t[2]), t[3]] for t in trips]

    def find(self, origin, dest):
        """List (mã chuyến, số chỗ) còn chỗ của tuyến, theo thứ tự chuyến."""
        key = route_key(origin, dest)
        return [(aim[0], aim[2]) for aim in self._trips if aim[1] == key and aim[2] > 0]

    def book(self, trip_id, qty):
        """Giữ qty chỗ; trả số chỗ còn lại."""
        if not isinstance(qty, int) or isinstance(qty, bool) or qty < 1 or qty > 5:
            raise ValueError("Số vé phải từ 1 đến 5")

        code = trip_id.strip().upper()
        for aim in self._trips:
            if aim[0].upper() == code:
                if qty > aim[2]:
                    raise ValueError(f"Chuyến {aim[0]} chỉ còn {aim[2]} chỗ")
                aim[2] -= qty
                return aim[2]
        raise ValueError(f"Không có chuyến {code}")

    def snapshot(self):
        """List (mã, điểm đi, điểm đến, số chỗ) theo thứ tự chuyến (tên điểm ở dạng khóa)."""
        return [(aim[0], aim[1][0], aim[1][1], aim[2]) for aim in self._trips]


class SearchV2:
    """Giải pháp 2: cùng giao diện và thông báo với SearchV1."""

    def __init__(self, trips):
        self._trips = []
        self._by_id = {}
        self._by_route = {}

        for trip_id, origin, dest, seats in trips:
            key = route_key(origin, dest)
            record = [trip_id, key, seats]
            self._trips.append(record)
            self._by_id[trip_id.strip().upper()] = record
            self._by_route.setdefault(key, []).append(record)

    def find(self, origin, dest):
        """List (mã chuyến, số chỗ) còn chỗ của tuyến, theo thứ tự chuyến."""
        key = route_key(origin, dest)
        route_trips = self._by_route.get(key)
        if not route_trips:
            return []
        return [(t[0], t[2]) for t in route_trips if t[2] > 0]

    def book(self, trip_id, qty):
        """Giữ qty chỗ; trả số chỗ còn lại."""
        if not isinstance(qty, int) or isinstance(qty, bool) or qty < 1 or qty > 5:
            raise ValueError("Số vé phải từ 1 đến 5")

        code = trip_id.strip().upper()
        record = self._by_id.get(code)
        if record is None:
            raise ValueError(f"Không có chuyến {code}")

        if qty > record[2]:
            raise ValueError(f"Chuyến {record[0]} chỉ còn {record[2]} chỗ")

        record[2] -= qty
        return record[2]

    def snapshot(self):
        """List (mã, điểm đi, điểm đến, số chỗ) theo thứ tự chuyến (tên điểm ở dạng khóa)."""
        return [(t[0], t[1][0], t[1][1], t[2]) for t in self._trips]


class Station:
    """Có sẵn. Quầy bán vé: đối tượng tìm kiếm đang dùng."""

    def __init__(self, search):
        self.search = search


def make_station(cls=SearchV1):
    """Có sẵn. Dữ liệu mẫu: 6 chuyến."""
    return Station(cls([("VX101", "Hà Nội", "Sa Pa", 4), ("VX102", "Hà Nội", "Hải Phòng", 20), ("VX103", "hà nội ", "Sa Pa", 0),
                        ("VX104", "Hà Nội", "Sa Pa", 12), ("VX105", "Sa Pa", "Hà Nội", 9), ("VX106", "Hà Nội", "Ninh Bình", 2)]))


def find_message(station, origin, dest):
    """Dòng kết quả tìm chuyến."""
    origin_clean = origin.strip()
    dest_clean = dest.strip()
    found = station.search.find(origin_clean, dest_clean)
    if not found:
        return f"Không có chuyến còn chỗ từ {origin_clean} đến {dest_clean}"
    items = ", ".join(f"{trip_id} ({seats} chỗ)" for trip_id, seats in found)
    return f"Còn chỗ: {items}"


def book_ticket(station, trip_text, qty_text):
    """Giữ chỗ từ dữ liệu nhập; trả (mã chuyến, số chỗ còn)."""
    trip_id = trip_text.strip().upper()
    qty_str = qty_text.strip()
    try:
        qty = int(qty_str)
    except ValueError:
        raise ValueError("Số vé phải từ 1 đến 5")

    remaining = station.search.book(trip_id, qty)
    return (trip_id, remaining)


def switch(station, cls):
    """Đổi giải pháp, giữ nguyên chuyến và số chỗ."""
    station.search = cls(station.search.snapshot())


def workload(cls, n):
    """Có sẵn. n chuyến trên n // 10 tuyến; n lần tìm và n lần giữ chỗ."""
    rng = random.Random(7)
    trips = [("T%06d" % i, "A%d" % (i % (n // 10)), "B", 50) for i in range(n)]
    s = cls(trips)
    for i in range(n):
        s.find("A%d" % rng.randrange(n // 10), "B")
        s.book("T%06d" % rng.randrange(n), 1)


def benchmark(sizes):
    """Mỗi n: (n, ms giải pháp 1, ms giải pháp 2) của workload."""
    results = []
    for n in sizes:
        t1 = timeit.timeit(lambda: workload(SearchV1, n), number=1) * 1000
        t2 = timeit.timeit(lambda: workload(SearchV2, n), number=1) * 1000
        results.append((n, round(t1, 1), round(t2, 1)))
    return results