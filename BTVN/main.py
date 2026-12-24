"""Chương trình menu dòng lệnh tìm vé Vexere. Chạy: python main.py"""
from tim_ve import SearchV1, SearchV2, make_station, find_message, book_ticket, switch, benchmark

SIZES = (2000, 4000, 8000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VEXERE - TÌM VÉ XE KHÁCH =====")
    print("1. Tìm chuyến còn chỗ")
    print("2. Giữ chỗ")
    print("3. Chọn giải pháp tìm kiếm")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    station = make_station(SearchV1)

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        match choice:
            case "1":
                origin = input("Điểm đi: ")
                dest = input("Điểm đến: ")
                print(find_message(station, origin, dest))

            case "2":
                trip_text = input("Mã chuyến: ")
                qty_text = input("Số vé: ")
                try:
                    trip_id, remaining = book_ticket(station, trip_text, qty_text)
                    print(f"Đã giữ chỗ trên {trip_id}. Còn {remaining} chỗ.")
                except ValueError as e:
                    print(f"Lỗi: {e}")

            case "3":
                print("1. Giải pháp 1 (SearchV1)")
                print("2. Giải pháp 2 (SearchV2)")
                sub_choice = input("Chọn giải pháp (1-2): ").strip()
                match sub_choice:
                    case "1":
                        switch(station, SearchV1)
                        print("Đã chuyển sang giải pháp 1.")
                    case "2":
                        switch(station, SearchV2)
                        print("Đã chuyển sang giải pháp 2.")
                    case _:
                        print("Lỗi: Lựa chọn không hợp lệ")

            case "4":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for n, t1, t2 in benchmark(SIZES):
                    print(f"{n} | {t1:.1f} | {t2:.1f}")

            case "5":
                print("Tạm biệt!")
                break

            case _:
                print("Lỗi: Lựa chọn không hợp lệ")


if __name__ == "__main__":
    main()