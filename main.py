"""Chương trình menu dòng lệnh quét vé Lotte Cinema. Chạy: python main.py"""
from quet_ve import make_show, scan, refund, arrived_line, not_arrived


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== LOTTE CINEMA - SOÁT VÉ =====")
    print("1. Quét vé")
    print("2. Hoàn vé")
    print("3. Thống kê suất chiếu")
    print("4. Thoát")


def show_stats(tickets, scanned):
    """Menu phụ thống kê: 1 là số khách đã vào, 2 là vé chưa vào theo thứ tự bán."""
    print()
    print("--- Thống kê suất chiếu ---")
    print("1. Số khách đã vào")
    print("2. Vé chưa vào")
    choice = input("Chọn thống kê (1-2): ").strip()
    if choice == "1":
        print(arrived_line(tickets, scanned))
    elif choice == "2":
        waiting = not_arrived(tickets, scanned)
        if waiting:
            print("Chưa vào: " + ", ".join(waiting))
        else:
            print("Chưa vào: không có")
    else:
        print("Lựa chọn không hợp lệ.")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-4; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    tickets = make_show()  # mã vé -> ghế (dict, theo thứ tự bán)
    scanned = set()        # mã vé đã quét (set, tra O(1))
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-4): ").strip()
            if choice == "1":
                seat = scan(tickets, scanned, input("Mã vé: "))
                print("Mời vào, ghế %s." % seat)
            elif choice == "2":
                seat = refund(tickets, scanned, input("Mã vé: "))
                print("Đã hoàn vé, ghế %s được mở bán lại." % seat)
            elif choice == "3":
                show_stats(tickets, scanned)
            elif choice == "4":
                print(arrived_line(tickets, scanned) + ". Đóng cửa phòng chiếu!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")
        except ValueError as error:  # lỗi nghiệp vụ: báo rồi quay lại menu, không dừng chương trình
            print("Lỗi: " + str(error))
        except EOFError:  # hết dữ liệu nhập (ví dụ chạy tự động): thoát gọn, không báo lỗi
            print()
            print(arrived_line(tickets, scanned) + ". Đóng cửa phòng chiếu!")
            break


if __name__ == "__main__":
    main()
