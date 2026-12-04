"""Hand-written data structures used by RoomSplit (no heapq / deque)."""


class Stack:
    """Array-based stack. push/pop/peek are O(1)."""

    def __init__(self):
        self._data = []

    def push(self, item):
        self._data.append(item)

    def pop(self):
        if not self._data:
            raise IndexError("pop from empty stack")
        return self._data.pop()

    def peek(self):
        if not self._data:
            raise IndexError("peek at empty stack")
        return self._data[-1]

    def is_empty(self):
        return len(self._data) == 0

    def __len__(self):
        return len(self._data)


class MaxHeap:
    """Array-based binary max-heap of comparable items (e.g. (amount, name)).

    push: O(log n)   pop: O(log n)   peek: O(1)
    Children of index i are 2i+1 and 2i+2; parent is (i-1)//2.
    """

    def __init__(self):
        self._a = []

    def push(self, item):
        self._a.append(item)
        self._sift_up(len(self._a) - 1)

    def pop(self):
        if not self._a:
            raise IndexError("pop from empty heap")
        top = self._a[0]
        last = self._a.pop()
        if self._a:
            self._a[0] = last
            self._sift_down(0)
        return top

    def peek(self):
        if not self._a:
            raise IndexError("peek at empty heap")
        return self._a[0]

    def is_empty(self):
        return len(self._a) == 0

    def __len__(self):
        return len(self._a)

    def _sift_up(self, i):
        while i > 0:
            parent = (i - 1) // 2
            if self._a[i] > self._a[parent]:
                self._a[i], self._a[parent] = self._a[parent], self._a[i]
                i = parent
            else:
                break

    def _sift_down(self, i):
        n = len(self._a)
        while True:
            left, right, largest = 2 * i + 1, 2 * i + 2, i
            if left < n and self._a[left] > self._a[largest]:
                largest = left
            if right < n and self._a[right] > self._a[largest]:
                largest = right
            if largest == i:
                break
            self._a[i], self._a[largest] = self._a[largest], self._a[i]
            i = largest
