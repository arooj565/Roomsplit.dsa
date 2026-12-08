"""Hand-written doubly linked list (used for the RoomSplit history log)."""


class _Node:
    """One list node holding a value plus prev and next pointers. O(1)."""

    def __init__(self, value):
        """Create an unlinked node (prev and next are None). O(1)."""
        self.value = value
        self.prev = None
        self.next = None


class DoublyLinkedList:
    """Doubly linked list with head (oldest) and tail (newest) pointers.

    Each node points to the node before and after it, so adding or removing
    at the tail needs no walking. append, remove_last, is_empty and __len__
    are O(1); iter_forward and iter_backward are O(n).
    """

    def __init__(self):
        """Create an empty list: head and tail are None, size is 0. O(1)."""
        self.head = None
        self.tail = None
        self._size = 0

    def append(self, item):
        """Add item after the current tail (or as the only node). O(1)."""
        node = _Node(item)
        if self.tail is None:
            self.head = node
        else:
            node.prev = self.tail
            self.tail.next = node
        self.tail = node
        self._size += 1

    def remove_last(self):
        """Remove and return the newest item; IndexError if empty. O(1)."""
        if self.tail is None:
            raise IndexError("remove from empty list")
        node = self.tail
        self.tail = node.prev
        if self.tail is None:
            self.head = None
        else:
            self.tail.next = None
        node.prev = None
        self._size -= 1
        return node.value

    def iter_forward(self):
        """Generator yielding items from oldest to newest. O(n)."""
        node = self.head
        while node is not None:
            yield node.value
            node = node.next

    def iter_backward(self):
        """Generator yielding items from newest to oldest. O(n)."""
        node = self.tail
        while node is not None:
            yield node.value
            node = node.prev

    def is_empty(self):
        """True if the list holds no items. O(1)."""
        return self._size == 0

    def __len__(self):
        """Number of items stored. O(1)."""
        return self._size
