"""Lịch sử nghe gần đây: danh sách liên kết đôi, bài vừa nghe nằm ở đầu. Mỗi node giữ chuỗi "MÃ_BÀI - TÊN_BÀI"."""


class Node:
    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None


class RecentHistory:
    def __init__(self, limit=4):
        self.head = None
        self.tail = None
        self.size = 0
        self.limit = limit

    @staticmethod
    def _normalize_code(code):
        return code.strip().upper()

    def _find_node(self, code):
        current = self.head
        while current is not None:
            if current.value.split(" - ", 1)[0] == code:
                return current
            current = current.next
        return None

    def _detach(self, node):
        """Gỡ node khỏi danh sách và cập nhật hai đầu cùng số lượng."""
        if node.prev is None:
            self.head = node.next
        else:
            node.prev.next = node.next

        if node.next is None:
            self.tail = node.prev
        else:
            node.next.prev = node.prev

        node.prev = None
        node.next = None
        self.size -= 1

    def _add_first(self, node):
        """Đưa node hiện có lên đầu danh sách."""
        node.prev = None
        node.next = self.head

        if self.head is None:
            self.tail = node
        else:
            self.head.prev = node

        self.head = node
        self.size += 1

    def record(self, code, title):
        code = self._normalize_code(code)
        title = title.strip()
        value = f"{code} - {title}"

        existing = self._find_node(code)
        if existing is not None:
            if existing is self.head:
                return f"Bài {code} đang ở đầu lịch sử."

            self._detach(existing)
            self._add_first(existing)
            return f"Đã đưa lên đầu: {existing.value}"

        self._add_first(Node(value))
        if self.size > self.limit:
            oldest_value = self.tail.value
            self._detach(self.tail)
            return f"Đã ghi: {value} (bỏ bài cũ nhất: {oldest_value})"

        return f"Đã ghi: {value}"

    def remove_song(self, code):
        code = self._normalize_code(code)
        node = self._find_node(code)
        if node is None:
            return f"Không tìm thấy bài {code} trong lịch sử."

        value = node.value
        self._detach(node)
        return f"Đã xóa khỏi lịch sử: {value}"

    def to_lines(self):
        if self.head is None:
            return ["Chưa có lịch sử nghe."]

        lines = []
        current = self.head
        position = 1
        while current is not None:
            lines.append(f"{position}. {current.value}")
            current = current.next
            position += 1
        return lines

    def to_lines_oldest_first(self):
        if self.tail is None:
            return ["Chưa có lịch sử nghe."]

        lines = []
        current = self.tail
        position = 1
        while current is not None:
            lines.append(f"{position}. {current.value}")
            current = current.prev
            position += 1
        return lines


if __name__ == "__main__":
    history = RecentHistory(limit=4)
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("  zm002 ", " Mưa đêm "))
    print(history.record("ZM003", "Đường về nhà"))
    print(history.record("zm001", "Bình minh trên phố"))
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("ZM004", "Phố cũ"))
    print(history.record("ZM005", "Gió qua thềm"))
    for line in history.to_lines():
        print(line)
    print("Từ cũ đến mới:")
    for line in history.to_lines_oldest_first():
        print(line)
    print("Số bài trong lịch sử:", history.size)
    print(history.remove_song("ZM999"))
    print(history.remove_song("zm003"))
    print(history.remove_song("ZM005"))
    for line in history.to_lines():
        print(line)
    print("Bài cũ nhất:", history.tail.value)
