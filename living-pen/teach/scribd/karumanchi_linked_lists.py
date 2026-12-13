"""Linked lists + dynamic arrays (Karumanchi Ch.3, sections 3.1-3.6).

Covers, in our own code:
  - singly linked list: traverse, length O(n), insert at beginning
    (O(1), two pointer updates), at end (O(n) walk to tail), in middle
  - array vs list trade-off: O(1) random access vs O(n) access, O(n)
    insertion shift vs O(1) insertion once positioned
  - dynamic array doubling (book 3.4): append is O(1) amortised --
    the expensive doubling copies are rare, so the average cost per
    append stays constant (amortised analysis, book 1.27)
"""


class Node:
    __slots__ = ("data", "next")

    def __init__(self, data, nxt=None):
        self.data = data
        self.next = nxt


class SinglyLinkedList:
    def __init__(self):
        self.head = None

    def to_list(self):
        out, cur = [], self.head
        while cur is not None:      # traverse: follow pointers until NULL
            out.append(cur.data)
            cur = cur.next
        return out

    def length(self):
        n, cur = 0, self.head
        while cur is not None:
            n += 1
            cur = cur.next
        return n                    # Time O(n), Space O(1)

    def insert_beginning(self, data):
        node = Node(data)
        node.next = self.head       # 1) new node points at current head
        self.head = node            # 2) head points at new node  -> O(1)

    def insert_end(self, data):
        node = Node(data)
        if self.head is None:
            self.head = node
            return
        cur = self.head
        while cur.next is not None:  # walk to the tail -> O(n)
            cur = cur.next
        cur.next = node

    def insert_at(self, pos, data):
        """Insert so the new node ends up at position pos (0-based)."""
        if pos <= 0:
            self.insert_beginning(data)
            return
        node = Node(data)
        cur = self.head
        for _ in range(pos - 1):
            if cur is None:
                raise IndexError("position out of range")
            cur = cur.next
        node.next = cur.next
        cur.next = node


class DynamicArray:
    """Append-only array that doubles when full, halves when < 1/2 full
    (book 3.4). Tracks total element-copies to show amortised O(1)."""

    def __init__(self, capacity=1):
        self._cap = capacity
        self._buf = [None] * capacity
        self._n = 0
        self.copies = 0             # work spent copying on resizes

    def append(self, x):
        if self._n == self._cap:    # full -> double
            self._cap *= 2
            new = [None] * self._cap
            for i in range(self._n):
                new[i] = self._buf[i]
                self.copies += 1
            self._buf = new
        self._buf[self._n] = x
        self._n += 1

    def __len__(self):
        return self._n


if __name__ == "__main__":
    ll = SinglyLinkedList()
    ll.insert_beginning(3)
    ll.insert_beginning(2)
    ll.insert_beginning(1)
    assert ll.to_list() == [1, 2, 3] and ll.length() == 3
    ll.insert_end(4)
    assert ll.to_list() == [1, 2, 3, 4]
    ll.insert_at(2, 99)
    assert ll.to_list() == [1, 2, 99, 3, 4]
    print("singly linked list:", ll.to_list(), "| length", ll.length(), " OK")

    # Amortised analysis demo (book 1.27 + 3.4): 100k appends, total
    # copies must stay ~2x the number of elements -> O(1) per append.
    da = DynamicArray()
    N = 100_000
    for i in range(N):
        da.append(i)
    assert len(da) == N
    avg_copy_per_append = da.copies / N
    print(f"dynamic array: {N} appends, {da.copies} copies "
          f"-> {avg_copy_per_append:.2f} copies/append (amortised O(1))")
    assert avg_copy_per_append < 2.0
    print("ALL LINKED-LIST / DYNAMIC-ARRAY CHECKS PASSED")
