"""Hand-written circular queue (fixed-size ring buffer) used by the chore rotation."""


class CircularQueue:
    """Fixed-capacity FIFO queue stored in a plain list.

    Keeps a front index and a size count; the next free slot is
    (front + size) % capacity, so the queue wraps around the end of the list.
    enqueue/dequeue/front/is_empty/is_full/__len__ are O(1); to_list is O(n).
    """

    def __init__(self, capacity):
        """Create an empty queue with `capacity` slots (int >= 1). O(capacity)."""
        if not isinstance(capacity, int) or isinstance(capacity, bool) or capacity < 1:
            raise ValueError("capacity must be an integer >= 1")
        self._capacity = capacity
        self._data = [None] * capacity
        self._front = 0
        self._size = 0

    def enqueue(self, item):
        """Add item at the back; IndexError('queue is full') if full. O(1)."""
        if self._size == self._capacity:
            raise IndexError("queue is full")
        self._data[(self._front + self._size) % self._capacity] = item
        self._size += 1

    def dequeue(self):
        """Remove and return the front item; IndexError('queue is empty') if empty. O(1)."""
        if self._size == 0:
            raise IndexError("queue is empty")
        item = self._data[self._front]
        self._data[self._front] = None
        self._front = (self._front + 1) % self._capacity
        self._size -= 1
        return item

    def front(self):
        """Return the front item without removing it; IndexError if empty. O(1)."""
        if self._size == 0:
            raise IndexError("queue is empty")
        return self._data[self._front]

    def is_empty(self):
        """True if the queue holds no items. O(1)."""
        return self._size == 0

    def is_full(self):
        """True if the queue holds `capacity` items. O(1)."""
        return self._size == self._capacity

    def to_list(self):
        """Return the items from front to back as a new list. O(n)."""
        return [self._data[(self._front + i) % self._capacity] for i in range(self._size)]

    def __len__(self):
        """Number of items stored. O(1)."""
        return self._size
