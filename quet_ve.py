"""Quét vé vào phòng chiếu Lotte Cinema: chặn vé quét hai lần, vé lạ, thống kê khách đã vào."""


def make_show():
    """Có sẵn. Vé của suất chiếu mẫu: mã vé -> ghế, theo thứ tự bán."""
    return {"LT1001": "F07", "LT1002": "F08", "LT1003": "G01", "LT1004": "G02",
            "LT1005": "H10", "LT1006": "H11", "LT1007": "A01", "LT1008": "A02"}


def normalize_code(code_text):
    """Hàm phụ: bỏ khoảng trắng hai đầu và đổi thành chữ in hoa (mã vé không phân biệt hoa thường)."""
    return code_text.strip().upper()


def scan(tickets, scanned, code_text):
    """Quét một vé; trả ghế. scanned là set mã vé đã quét."""
    code = normalize_code(code_text)
    # tickets là dict, scanned là set: hai phép kiểm tra bên dưới đều O(1) trung bình,
    # không duyệt danh sách vé nên suất 100.000 vé vẫn quét nhanh.
    if code not in tickets:  # vé của suất khác hoặc vé đã hoàn (đã bị xóa khỏi tickets)
        raise ValueError("Vé không thuộc suất chiếu này: " + code)
    if code in scanned:
        raise ValueError("Vé %s đã quét, ghế %s" % (code, tickets[code]))
    scanned.add(code)  # chỉ ghi nhận sau khi mọi kiểm tra đã qua
    return tickets[code]


def refund(tickets, scanned, code_text):
    """Hoàn vé chưa quét; trả ghế được trả lại."""
    code = normalize_code(code_text)
    if code not in tickets:
        raise ValueError("Vé không thuộc suất chiếu này: " + code)
    if code in scanned:  # vé đã quét thì không hoàn, vẫn tính là đã vào
        raise ValueError("Vé đã quét, không hoàn được")
    return tickets.pop(code)  # xóa khỏi suất chiếu, O(1); ghế được trả về để mở bán lại


def arrived_line(tickets, scanned):
    """Dòng "Đã vào k/n khách"."""
    # len() của set và dict đều O(1); vé đã hoàn không còn trong tickets nên n giảm theo.
    return "Đã vào %d/%d khách" % (len(scanned), len(tickets))


def not_arrived(tickets, scanned):
    """List "mã (ghế)" của vé chưa quét, theo thứ tự bán."""
    # dict giữ thứ tự chèn nên duyệt tickets là duyệt theo thứ tự bán; mỗi vé tra scanned O(1).
    return ["%s (%s)" % (code, seat) for code, seat in tickets.items() if code not in scanned]
