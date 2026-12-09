import unittest

from engine import RoomSplit
from linked_list import DoublyLinkedList


class TestDoublyLinkedList(unittest.TestCase):
    """Tests for DoublyLinkedList."""

    def make(self, *items):
        """Build a list holding the given items in order."""
        h = DoublyLinkedList()
        for x in items:
            h.append(x)
        return h

    def test_append_and_iterate_both_ways(self):
        """Items come out oldest-first going forward and newest-first going backward."""
        h = self.make("a", "b", "c")
        self.assertEqual(list(h.iter_forward()), ["a", "b", "c"])
        self.assertEqual(list(h.iter_backward()), ["c", "b", "a"])
        self.assertEqual(list(DoublyLinkedList().iter_forward()), [])
        self.assertEqual(list(DoublyLinkedList().iter_backward()), [])

    def test_remove_last(self):
        """remove_last returns the newest item and shrinks the list."""
        h = self.make("a", "b", "c")
        self.assertEqual(h.remove_last(), "c")
        self.assertEqual(len(h), 2)
        self.assertEqual(list(h.iter_forward()), ["a", "b"])

    def test_remove_last_single_item(self):
        """Removing the only item leaves an empty list that still works."""
        h = self.make("x")
        self.assertEqual(h.remove_last(), "x")
        self.assertTrue(h.is_empty())
        self.assertIsNone(h.head)
        self.assertIsNone(h.tail)
        h.append("y")
        self.assertEqual(list(h.iter_forward()), ["y"])
        self.assertEqual(list(h.iter_backward()), ["y"])

    def test_remove_last_empty_raises(self):
        """remove_last on an empty list raises IndexError."""
        with self.assertRaises(IndexError):
            DoublyLinkedList().remove_last()
        h = self.make("a")
        h.remove_last()
        with self.assertRaises(IndexError):
            h.remove_last()

    def test_length_after_each_operation(self):
        """len and is_empty follow every append and remove_last."""
        h = DoublyLinkedList()
        self.assertEqual(len(h), 0)
        self.assertTrue(h.is_empty())
        for i in range(1, 4):
            h.append(i)
            self.assertEqual(len(h), i)
        self.assertFalse(h.is_empty())
        for i in (2, 1, 0):
            h.remove_last()
            self.assertEqual(len(h), i)
        self.assertTrue(h.is_empty())

    def test_pointers_after_remove_last(self):
        """prev and next pointers are correct after remove_last."""
        h = self.make("a", "b", "c")
        h.remove_last()
        self.assertEqual(h.tail.value, "b")
        self.assertIsNone(h.tail.next)
        self.assertEqual(h.tail.prev.value, "a")
        self.assertIs(h.tail.prev, h.head)
        self.assertIsNone(h.head.prev)
        self.assertIs(h.head.next, h.tail)
        h.append("d")
        self.assertIs(h.tail.prev.next, h.tail)
        self.assertEqual(list(h.iter_backward()), ["d", "b", "a"])

    def test_roomsplit_history_order(self):
        """RoomSplit logs its history in the order things happened."""
        r = RoomSplit()
        r.add_roommate("A")
        r.add_roommate("B")
        r.add_expense("A", 1000, participants=["B"])
        r.undo()
        self.assertIsInstance(r.history, DoublyLinkedList)
        self.assertEqual(list(r.history.iter_forward()), [
            "Added roommate A",
            "Added roommate B",
            "A paid 10.00",
            "Undid last action (expense)",
        ])
        self.assertEqual(list(r.history.iter_backward())[0], "Undid last action (expense)")
        self.assertEqual(len(r.history), 4)


if __name__ == "__main__":
    unittest.main()
