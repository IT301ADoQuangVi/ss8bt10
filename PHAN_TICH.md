# Phân tích và thiết kế: lịch sử "Nghe gần đây"

## 1. Phân tích Input / Output

| Chức năng | Đầu vào | Kết quả thông thường | Trường hợp đặc biệt |
|---|---|---|---|
| `record(code, title)` | `code: str`, `title: str`; xóa khoảng trắng hai đầu, chuyển `code` thành chữ hoa | Bài chưa có: thêm node ở đầu, trả `Đã ghi: MÃ_BÀI - TÊN_BÀI` | Bài đã ở đầu: trả `Bài MÃ_BÀI đang ở đầu lịch sử.` và giữ nguyên. Bài đã có ở giữa/cuối: chuyển chính node đó lên đầu, trả `Đã đưa lên đầu: ...`, `size` không đổi. Vượt `limit`: thêm đầu rồi gỡ `tail`, trả thông báo có `(bỏ bài cũ nhất: ...)` |
| `remove_song(code)` | `code: str`, chuẩn hóa bằng `strip().upper()` | Tìm thấy: gỡ node, trả `Đã xóa khỏi lịch sử: ...` | Không tìm thấy: trả `Không tìm thấy bài MÃ_BÀI trong lịch sử.` và không đổi danh sách. Xóa đầu, cuối hoặc node duy nhất đều cập nhật đúng `head`, `tail`, liên kết và `size` |
| `to_lines()` | Không có tham số | Trả `list[str]` đánh số từ 1, duyệt `head` theo `next` | Danh sách rỗng: [`Chưa có lịch sử nghe.`] |
| `to_lines_oldest_first()` | Không có tham số | Trả `list[str]` đánh số từ 1, duyệt `tail` theo `prev` | Danh sách rỗng: [`Chưa có lịch sử nghe.`] |

## 2. Đề xuất giải pháp và tổ chức mã

Dùng hai phương thức phụ để tránh lặp thao tác sửa liên kết:

- `_detach(node)`: gỡ một node khỏi danh sách. Nếu thiếu `prev` thì cập nhật `head`; nếu thiếu `next` thì cập nhật `tail`; nếu có node kề thì nối `prev.next` với `next` và `next.prev` với `prev`. Sau đó đặt `node.prev`, `node.next` về `None` và giảm `size`.
- `_add_first(node)`: đưa node có sẵn lên đầu. Đặt `node.prev = None`, `node.next = head`; nếu danh sách không rỗng thì cập nhật `head.prev`, nếu rỗng thì cập nhật `tail`; cuối cùng cập nhật `head` và tăng `size`.

### Bốn trường hợp gỡ node

**1. Gỡ node ở đầu**

```text
Trước:  head -> [A] <-> [B] <-> [C] <- tail
Gỡ A:   head ------> [B] <-> [C] <- tail
```

Cập nhật `head = node.next`, sau đó đặt `head.prev = None`. `tail` không đổi. Nếu A là node duy nhất thì cả `head` và `tail` đều thành `None`.

**2. Gỡ node ở giữa**

```text
Trước:  head -> [A] <-> [B] <-> [C] <- tail
Gỡ B:   head -> [A] <------------> [C] <- tail
```

Cập nhật `A.next = C` và `C.prev = A`. `head`, `tail` không đổi.

**3. Gỡ node ở cuối**

```text
Trước:  head -> [A] <-> [B] <-> [C] <- tail
Gỡ C:   head -> [A] <-> [B] <- tail
```

Cập nhật `tail = node.prev`, sau đó đặt `tail.next = None`. `head` không đổi.

**4. Gỡ node duy nhất**

```text
Trước:  head, tail -> [A]
Sau:    head = None, tail = None
```

Vì node không có `prev` và `next`, cập nhật cả `head` lẫn `tail` thành `None`. `size` giảm về 0.

Trong cả bốn trường hợp, `_detach` đều tách node khỏi danh sách và xóa hai liên kết cũ của chính node đó. Nhờ kiểm tra `node.prev` và `node.next`, một đoạn mã xử lý được mọi vị trí.

## 3. Mã giả của `record(code, title)`

1. Chuẩn hóa `code = code.strip().upper()` và `title = title.strip()`.
2. Duyệt từ `head` để tìm node có mã bài trùng `code`.
3. Nếu tìm thấy node:
   - Nếu node chính là `head`, trả thông báo bài đang ở đầu, không thay đổi gì.
   - Nếu node nằm ở giữa hoặc cuối, gọi `_detach(node)` rồi `_add_first(node)`. Trả thông báo đã đưa bài lên đầu. Vì một lần giảm và một lần tăng `size`, tổng số bài không đổi.
4. Nếu không tìm thấy:
   - Tạo node mới chứa chuỗi `code - title`, gọi `_add_first(node)`.
   - Nếu `size > limit`, lưu giá trị của `tail`, gọi `_detach(tail)` để bỏ bài cũ nhất và trả thông báo có tên bài bị bỏ.
   - Nếu chưa vượt giới hạn, trả thông báo đã ghi.

## 4. Chi phí Big-O thời gian

Gọi `n` là số bài trong lịch sử trước khi thực hiện thao tác.

| Chức năng | Big-O thời gian | Lý do |
|---|---|---|
| `record` | O(n) | Tìm bài trùng mã cần duyệt tối đa n node. Các thao tác gỡ, thêm đầu và bỏ `tail` đều O(1) |
| `remove_song` | O(n) | Cần tìm node theo mã; khi tìm thấy, `_detach` chỉ sửa một số liên kết nên O(1) |
| `to_lines` | O(n) | Duyệt toàn bộ n node từ `head` theo `next` |
| `to_lines_oldest_first` | O(n) | Duyệt toàn bộ n node từ `tail` theo `prev` |

Trong `record`, bước tìm node theo mã là **O(n)**. Các bước `_detach`, `_add_first`, cập nhật `head`/`tail`/`size` và bỏ node `tail` khi vượt giới hạn đều là **O(1)**. Vì vậy tổng thời gian của `record` vẫn là **O(n)**.
