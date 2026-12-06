"""Hand-written binary min-heap (no heapq)."""


class MinHeap:
    """Array-based binary min-heap of comparable items, e.g. (due_date, chore_id).

    Same idea as MaxHeap in ds.py with the comparisons flipped: the smallest
    item is always at index 0. Children of index i are 2i+1 and 2i+2; the
    parent is (i-1)//2. push/pop are O(log n); peek is O(1).
    """

    def __init__(self):
        """Create an empty heap. O(1)."""
        self._a = []

    def push(self, item):
        """Add item and sift it up to its place. O(log n)."""
        self._a.append(item)
        self._sift_up(len(self._a) - 1)

    def pop(self):
        """Remove and return the smallest item; IndexError if empty. O(log n)."""
        if not self._a:
            raise IndexError("pop from empty heap")
        top = self._a[0]
        last = self._a.pop()
        if self._a:
            self._a[0] = last
            self._sift_down(0)
        return top

    def peek(self):
        """Return the smallest item without removing it; IndexError if empty. O(1)."""
        if not self._a:
            raise IndexError("peek at empty heap")
        return self._a[0]

    def is_empty(self):
        """True if the heap holds no items. O(1)."""
        return len(self._a) == 0

    def __len__(self):
        """Number of items stored. O(1)."""
        return len(self._a)

    def _sift_up(self, i):
        """Swap item i with its parent while it is smaller. O(log n)."""
        while i > 0:
            parent = (i - 1) // 2
            if self._a[i] < self._a[parent]:
                self._a[i], self._a[parent] = self._a[parent], self._a[i]
                i = parent
            else:
                break

    def _sift_down(self, i):
        """Swap item i with its smaller child while a child is smaller. O(log n)."""
        n = len(self._a)
        while True:
            left, right, smallest = 2 * i + 1, 2 * i + 2, i
            if left < n and self._a[left] < self._a[smallest]:
                smallest = left
            if right < n and self._a[right] < self._a[smallest]:
                smallest = right
            if smallest == i:
                break
            self._a[i], self._a[smallest] = self._a[smallest], self._a[i]
            i = smallest
