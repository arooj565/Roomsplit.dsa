import random
import unittest
from datetime import date

from chores import ChoreManager
from circular_queue import CircularQueue
from min_heap import MinHeap


class TestCircularQueue(unittest.TestCase):
    """Tests for CircularQueue."""

    def test_fifo_order(self):
        """Items come out in the order they went in."""
        q = CircularQueue(3)
        for x in "abc":
            q.enqueue(x)
        self.assertEqual(q.to_list(), ["a", "b", "c"])
        self.assertEqual([q.dequeue(), q.dequeue(), q.dequeue()], ["a", "b", "c"])

    def test_wrap_around(self):
        """The back of the queue wraps past the end of the list."""
        q = CircularQueue(3)
        for x in (1, 2, 3):
            q.enqueue(x)
        self.assertEqual(q.dequeue(), 1)
        q.enqueue(4)                       # lands in slot 0
        self.assertEqual(q.to_list(), [2, 3, 4])
        self.assertEqual(q.front(), 2)
        self.assertEqual(len(q), 3)
        self.assertTrue(q.is_full())

    def test_errors_empty_and_full(self):
        """Empty and full queues raise IndexError; bad capacity raises ValueError."""
        q = CircularQueue(1)
        self.assertTrue(q.is_empty())
        with self.assertRaises(IndexError):
            q.dequeue()
        with self.assertRaises(IndexError):
            q.front()
        q.enqueue("x")
        with self.assertRaises(IndexError):
            q.enqueue("y")
        with self.assertRaises(ValueError):
            CircularQueue(0)


class TestMinHeap(unittest.TestCase):
    """Tests for MinHeap."""

    def test_heap_sorts_ascending(self):
        """500 random numbers pop in ascending order."""
        h, data = MinHeap(), [random.randint(0, 1000) for _ in range(500)]
        for x in data:
            h.push(x)
        self.assertEqual(len(h), 500)
        self.assertEqual([h.pop() for _ in range(len(data))], sorted(data))

    def test_peek_and_errors(self):
        """peek shows the smallest; an empty heap raises IndexError."""
        h = MinHeap()
        with self.assertRaises(IndexError):
            h.pop()
        with self.assertRaises(IndexError):
            h.peek()
        h.push((date(2026, 12, 8), 2))
        h.push((date(2026, 12, 6), 1))
        self.assertEqual(h.peek(), (date(2026, 12, 6), 1))
        self.assertEqual(len(h), 2)


class TestChores(unittest.TestCase):
    """Tests for ChoreManager."""

    def test_rotation_wraps_around(self):
        """After 3 completions with 3 roommates the first person is up again."""
        cm = ChoreManager()
        cid = cm.add_chore("Dishes", ["Ali", "Sara", "Omar"], date(2026, 12, 6), 2)
        self.assertEqual(cid, 1)
        done = [cm.complete_chore(cid, date(2026, 12, 6))[0] for _ in range(3)]
        self.assertEqual(done, ["Ali", "Sara", "Omar"])
        self.assertEqual(cm.current_assignee(cid), "Ali")

    def test_complete_moves_to_next_person_and_new_due_date(self):
        """Completing returns (who did it, next person, new due date) and updates the chore."""
        cm = ChoreManager()
        cid = cm.add_chore("Dishes", ["Ali", "Sara", "Omar"], date(2026, 12, 6), 2)
        self.assertEqual(cm.current_assignee(cid), "Ali")
        self.assertEqual(cm.complete_chore(cid, date(2026, 12, 6)),
                         ("Ali", "Sara", date(2026, 12, 8)))
        self.assertEqual(cm.current_assignee(cid), "Sara")
        self.assertEqual(cm.list_chores(), [(1, "Dishes", "Sara", date(2026, 12, 8))])
        self.assertEqual(cm.completed_counts(), {"Ali": 1, "Sara": 0, "Omar": 0})
        self.assertEqual(cm.get_overdue(date(2026, 12, 9)),
                         [(1, "Dishes", "Sara", date(2026, 12, 8))])

    def test_overdue_in_due_date_order_and_not_today(self):
        """Overdue chores come back sorted by due date; today and later are excluded."""
        cm = ChoreManager()
        cm.add_chore("C", ["A"], date(2026, 12, 5), 1)    # due today -> not overdue
        cm.add_chore("B", ["A"], date(2026, 12, 3), 1)
        cm.add_chore("A", ["B"], date(2026, 12, 1), 1)
        cm.add_chore("D", ["A"], date(2026, 12, 9), 1)    # future
        today = date(2026, 12, 5)
        self.assertEqual(cm.get_overdue(today),
                         [(3, "A", "B", date(2026, 12, 1)),
                          (2, "B", "A", date(2026, 12, 3))])
        # it must not change anything: a second call gives the same answer
        self.assertEqual([x[0] for x in cm.get_overdue(today)], [3, 2])
        self.assertEqual(len(cm.get_overdue(date(2026, 12, 4))), 2)

    def test_stale_entries_never_returned(self):
        """After rescheduling, the old heap entry is not reported as overdue."""
        cm = ChoreManager()
        cid = cm.add_chore("Trash", ["Ali", "Sara"], date(2026, 12, 1), 7)
        cm.complete_chore(cid, date(2026, 12, 4))         # new due 2026-12-11
        self.assertEqual(cm.get_overdue(date(2026, 12, 6)), [])
        self.assertEqual(cm.get_overdue(date(2026, 12, 12)),
                         [(1, "Trash", "Sara", date(2026, 12, 11))])

    def test_same_date_reschedule_not_duplicated(self):
        """Completing early so the due date stays the same still reports the chore once."""
        cm = ChoreManager()
        cid = cm.add_chore("Dishes", ["Ali", "Sara"], date(2026, 12, 6), 2)
        cm.complete_chore(cid, date(2026, 12, 4))         # new due == old due
        self.assertEqual(cm.get_overdue(date(2026, 12, 10)),
                         [(1, "Dishes", "Sara", date(2026, 12, 6))])

    def test_errors(self):
        """Bad input raises ValueError; unknown ids raise KeyError."""
        cm = ChoreManager()
        d = date(2026, 12, 6)
        with self.assertRaises(ValueError):
            cm.add_chore("", ["A"], d, 1)
        with self.assertRaises(ValueError):
            cm.add_chore("X", [], d, 1)
        with self.assertRaises(ValueError):
            cm.add_chore("X", ["A"], d, 0)
        self.assertEqual(cm.list_chores(), [])             # failed adds change nothing
        self.assertEqual(cm.next_id, 1)
        with self.assertRaises(KeyError):
            cm.current_assignee(99)
        with self.assertRaises(KeyError):
            cm.complete_chore(99, d)

    def test_completed_counts_is_a_copy_and_keeps_existing_names(self):
        """Counts are copied out, and a name already counted is not reset."""
        cm = ChoreManager()
        a = cm.add_chore("Dishes", ["Ali", "Sara"], date(2026, 12, 6), 1)
        cm.complete_chore(a, date(2026, 12, 6))
        cm.add_chore("Trash", ["Ali", "Omar"], date(2026, 12, 7), 1)
        counts = cm.completed_counts()
        self.assertEqual(counts, {"Ali": 1, "Sara": 0, "Omar": 0})
        counts["Ali"] = 99
        self.assertEqual(cm.completed_counts()["Ali"], 1)


if __name__ == "__main__":
    unittest.main()
