# Phân tích và thiết kế: soát vé Lotte Cinema

Mã vé luôn được chuẩn hóa bằng `normalize_code` (bỏ khoảng trắng hai đầu, in hoa) nên `lt1001`, ` LT1001 ` đều là `LT1001`.

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Menu chính (`main`) | Lựa chọn: `str` | Chạy chức năng 1 đến 4 | Lựa chọn khác 1-4 (bẫy nhập menu sai): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` và quay lại menu |
| 1. Quét vé | Mã vé: `str` (viết hoa/thường, có khoảng trắng đều được) | `Mời vào, ghế F07.` (thêm mã vào `scanned`) | Bẫy 1 (quét hai lần): `Lỗi: Vé LT1001 đã quét, ghế F07`, số khách không đổi. Bẫy 2 (vé lạ hoặc vé đã hoàn): `Lỗi: Vé không thuộc suất chiếu này: LT2001`. Cả hai đều không đổi dữ liệu |
| 2. Hoàn vé | Mã vé: `str` | `Đã hoàn vé, ghế H10 được mở bán lại.` (vé bị xóa khỏi suất chiếu, tổng vé giảm 1) | Bẫy 3 (vé đã quét): `Lỗi: Vé đã quét, không hoàn được`, vé vẫn tính là đã vào. Vé lạ hoặc đã hoàn rồi: `Lỗi: Vé không thuộc suất chiếu này: <MÃ>` |
| 3. Thống kê (menu phụ) | Lựa chọn phụ: `str` | 1: `Đã vào 2/7 khách`. 2: `Chưa vào: LT1002 (F08), LT1004 (G02), ...` theo thứ tự bán | Bẫy 4: sau hoàn vé, mẫu số giảm (7 thay vì 8); tất cả đã vào thì in `Chưa vào: không có`; lựa chọn phụ khác 1-2: `Lựa chọn không hợp lệ.` |
| 4. Thoát | không có | `Đã vào 2/7 khách. Đóng cửa phòng chiếu!` rồi dừng vòng lặp | Hết dữ liệu nhập (EOF): vẫn thoát gọn, không báo lỗi |

Các hàm nghiệp vụ (trong `quet_ve.py`):

| Hàm | Đầu vào | Trả về | Lỗi |
|---|---|---|---|
| `scan(tickets, scanned, code_text)` | `dict`, `set`, `str` | `str` ghế | `ValueError` với thông báo ở trên |
| `refund(tickets, scanned, code_text)` | `dict`, `set`, `str` | `str` ghế được trả lại | `ValueError` |
| `arrived_line(tickets, scanned)` | `dict`, `set` | `str` dạng `Đã vào k/n khách` | không có |
| `not_arrived(tickets, scanned)` | `dict`, `set` | `list[str]` dạng `"mã (ghế)"` theo thứ tự bán (rỗng nếu tất cả đã vào) | không có |

Bẫy 5 (sự kiện lớn, 100.000 vé, quét 50.000 vé trong 2 giây): `scan` chỉ tra dict và set theo khóa, không duyệt danh sách vé. Chạy thật khoảng 0,02 giây.

## 2. Luồng chương trình

Hàm nghiệp vụ không `input()`/`print()`; chỉ `main.py` làm việc với bàn phím và màn hình. Hàm nghiệp vụ báo lỗi bằng `ValueError`, `main` bắt lại và in `Lỗi: <thông báo>` rồi quay về menu, nên chương trình không dừng vì lỗi dữ liệu.

```
tickets = make_show()        # dict: mã vé -> ghế, theo thứ tự bán
scanned = set()              # set: mã vé đã quét
lặp mãi:
    in menu; đọc lựa chọn (bỏ khoảng trắng)
    thử:
        nếu "1": ghế = scan(tickets, scanned, nhập "Mã vé: "); in "Mời vào, ghế <ghế>."
        nếu "2": ghế = refund(tickets, scanned, nhập "Mã vé: "); in "Đã hoàn vé, ghế <ghế> được mở bán lại."
        nếu "3": in menu phụ, đọc lựa chọn phụ
                 "1" -> in arrived_line; "2" -> in "Chưa vào: ..." (hoặc "không có"); khác -> "Lựa chọn không hợp lệ."
        nếu "4": in arrived_line + ". Đóng cửa phòng chiếu!" ; dừng
        khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
    bắt ValueError: in "Lỗi: " + thông báo
    bắt EOFError: thoát gọn như chức năng 4

scan(code):   chuẩn hóa -> không có trong tickets? lỗi "không thuộc" -> có trong scanned? lỗi "đã quét, ghế" -> thêm vào scanned -> trả ghế
refund(code): chuẩn hóa -> không có trong tickets? lỗi "không thuộc" -> có trong scanned? lỗi "đã quét, không hoàn được" -> tickets.pop(code)
```

Thứ tự kiểm tra trong `scan` là "không thuộc" rồi "đã quét": vé đã hoàn bị xóa khỏi `tickets` nên báo "không thuộc suất chiếu" (bẫy 2), và `tickets[code]` an toàn để lấy ghế khi báo "đã quét".

## 3. Sau từng thao tác

Theo màn hình mẫu và tiếp theo bằng kịch bản của `kiem_tra.py` (mục cuối). "Số vé của suất" là `len(tickets)`.

| Thao tác | scanned | Số vé của suất | Kết quả |
|---|---|---|---|
| Bắt đầu | { } | 8 | |
| Quét `LT1001` | {LT1001} | 8 | Mời vào, ghế F07. |
| Quét `lt1001` | {LT1001} | 8 | Lỗi: Vé LT1001 đã quét, ghế F07 |
| Quét `LT2001` | {LT1001} | 8 | Lỗi: Vé không thuộc suất chiếu này: LT2001 |
| Quét `lt1003` | {LT1001, LT1003} | 8 | Mời vào, ghế G01. |
| Hoàn `LT1005` | {LT1001, LT1003} | 7 | Đã hoàn vé, ghế H10 được mở bán lại. |
| Hoàn `LT1003` | {LT1001, LT1003} | 7 | Lỗi: Vé đã quét, không hoàn được |
| Thống kê 1 | {LT1001, LT1003} | 7 | Đã vào 2/7 khách |
| Thống kê 2 | {LT1001, LT1003} | 7 | Chưa vào: LT1002 (F08), LT1004 (G02), LT1006 (H11), LT1007 (A01), LT1008 (A02) |
| Thống kê 9 | {LT1001, LT1003} | 7 | Lựa chọn không hợp lệ. |
| Quét `LT1005` (đã hoàn) | {LT1001, LT1003} | 7 | Lỗi: Vé không thuộc suất chiếu này: LT1005 |
| Menu `8` | {LT1001, LT1003} | 7 | Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4. |
| Thoát | {LT1001, LT1003} | 7 | Đã vào 2/7 khách. Đóng cửa phòng chiếu! |

Mọi thao tác bị từ chối đều không đổi `scanned` lẫn số vé.

## 4. Dict, set và Big-O

**Vì sao vé của suất chiếu là dict:** mỗi vé cần gắn với một **ghế** (mã vé -> ghế) nên cần ánh xạ khóa-giá trị. Dict còn **giữ thứ tự chèn** nên duyệt `tickets` là duyệt theo thứ tự bán, đúng yêu cầu của danh sách "chưa vào". Dict cho phép tra khóa và xóa theo khóa (hoàn vé) trong O(1) trung bình.

**Vì sao vé đã quét là set:** với vé đã quét chỉ cần trả lời "đã quét chưa?", tức kiểm tra thành viên, không có giá trị đi kèm. Set tra bằng bảng băm, `code in scanned` là O(1) trung bình. Bản thử nghiệm dùng list nên `in` phải duyệt O(k) (k là số vé đã quét); với 50.000 lần quét trên suất 100.000 vé thì tổng khoảng 1,25 tỉ phép so sánh, gây nghẽn ở cổng. Set cũng tự bảo đảm không trùng mã. Tách `scanned` khỏi `tickets` còn giữ cho `tickets` nguyên vẹn (đúng thứ tự bán, ghế không bị sửa) khi quét.

Gọi n là số vé của suất, k là số vé đã quét. Độ dài mã vé coi như hằng số.

| Hàm | Thời gian | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| `scan` | O(1) trung bình | O(1) mỗi lần (thêm một mã vào set; tổng `scanned` là O(k)) | Hai lần tra khóa (dict, set) và một lần `add`; không duyệt danh sách |
| `refund` | O(1) trung bình | O(1) (giải phóng một mục của dict) | Tra dict, tra set, `dict.pop` theo khóa |
| `arrived_line` | O(1) | O(1) | `len` của set và dict lưu sẵn |
| `not_arrived` | O(n) | O(m) với m là số vé chưa vào (list kết quả; tối đa O(n)) | Duyệt mọi vé một lần, mỗi vé tra `scanned` O(1) |
| `normalize_code` (hàm phụ) | O(độ dài mã), coi như O(1) | O(độ dài mã) | `strip` và `upper` |

Tổng bộ nhớ của hệ thống là O(n + k) (dict n vé và set k mã). Trường hợp xấu nhất lý thuyết của dict/set là O(số phần tử) nếu băm đụng độ hàng loạt, nhưng không xảy ra với mã vé thông thường.
