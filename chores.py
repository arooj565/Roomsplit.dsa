"""Recurring chores with fair rotation. No print() or input() here.

Dates are datetime.date objects. A circular queue rotates who is next, a
min-heap finds overdue chores, and a dict stores the chore details.
"""
from datetime import date, datetime, timedelta

from circular_queue import CircularQueue
from min_heap import MinHeap


def _require_date(value, label):
    """Raise ValueError unless value is a datetime.date (not a datetime). O(1)."""
    if not isinstance(value, date) or isinstance(value, datetime):
        raise ValueError(f"{label} must be a datetime.date")


class ChoreManager:
    """Manages recurring chores.

    chores: chore_id -> {'name', 'queue' (CircularQueue of names), 'due' (date), 'repeat' (int days)}
    due_heap: MinHeap of (due_date, chore_id). Rescheduling leaves the old entry
    in the heap (lazy deletion); an entry is stale when its date differs from
    the chore's current due date, and stale entries are thrown away when seen.
    Complexity: add_chore O(m + log c), current_assignee O(1),
    complete_chore O(log c), get_overdue O(k log c), list_chores O(c),
    completed_counts O(n).
    """

    def __init__(self):
        """Create an empty manager. O(1)."""
        self.chores = {}
        self.due_heap = MinHeap()
        self.completed = {}
        self.next_id = 1

    def add_chore(self, name, roommates, due_date, repeat_days):
        """Add a recurring chore and return its id (1, 2, 3, ...).

        Builds a CircularQueue of the roommates in the given order, pushes
        (due_date, chore_id) on the heap and starts each new roommate's
        completed count at 0. ValueError on bad input. O(m + log c).
        """
        if not isinstance(name, str) or not name.strip():
            raise ValueError("chore name must not be empty")
        roommates = list(roommates)
        if not roommates:
            raise ValueError("a chore needs at least one roommate")
        for person in roommates:
            if not isinstance(person, str) or not person.strip():
                raise ValueError("roommate names must not be empty")
        _require_date(due_date, "due date")
        if not isinstance(repeat_days, int) or isinstance(repeat_days, bool) or repeat_days < 1:
            raise ValueError("repeat days must be an integer >= 1")

        queue = CircularQueue(len(roommates))
        for person in roommates:
            queue.enqueue(person)
        chore_id = self.next_id
        self.next_id += 1
        self.chores[chore_id] = {'name': name, 'queue': queue,
                                 'due': due_date, 'repeat': repeat_days}
        self.due_heap.push((due_date, chore_id))
        for person in roommates:
            if person not in self.completed:
                self.completed[person] = 0
        return chore_id

    def current_assignee(self, chore_id):
        """Return the name at the front of the chore's queue; KeyError if unknown. O(1)."""
        return self._get(chore_id)['queue'].front()

    def complete_chore(self, chore_id, today):
        """Mark the chore done today and rotate it.

        Moves the front person to the back of the queue, sets the new due date
        to today + repeat_days, adds 1 to that person's completed count and
        pushes the new (due, id) on the heap (the old entry becomes stale).
        Returns (person_who_did_it, next_assignee, new_due_date). O(log c).
        """
        chore = self._get(chore_id)
        _require_date(today, "today")
        queue = chore['queue']
        person = queue.dequeue()
        queue.enqueue(person)
        new_due = today + timedelta(days=chore['repeat'])
        chore['due'] = new_due
        self.completed[person] += 1
        self.due_heap.push((new_due, chore_id))
        return (person, queue.front(), new_due)

    def get_overdue(self, today):
        """Return (chore_id, name, assignee, due_date) for chores due before today.

        Pops entries while the top date is before today, drops stale ones
        (date != the chore's current due date) and repeated entries of the same
        chore, then pushes the valid ones back so nothing changes. The result
        is in due-date order. O(k log c) for k entries examined.
        """
        _require_date(today, "today")
        valid = []
        seen = set()
        while not self.due_heap.is_empty() and self.due_heap.peek()[0] < today:
            entry = self.due_heap.pop()
            due, chore_id = entry
            if self.chores[chore_id]['due'] != due or chore_id in seen:
                continue
            seen.add(chore_id)
            valid.append(entry)
        result = []
        for entry in valid:
            due, chore_id = entry
            chore = self.chores[chore_id]
            result.append((chore_id, chore['name'], chore['queue'].front(), due))
            self.due_heap.push(entry)
        return result

    def list_chores(self):
        """Return (chore_id, name, assignee, due_date) for every chore, by chore_id. O(c)."""
        result = []
        for chore_id in range(1, self.next_id):
            chore = self.chores[chore_id]
            result.append((chore_id, chore['name'], chore['queue'].front(), chore['due']))
        return result

    def completed_counts(self):
        """Return a copy of {name: number of chores completed}. O(n)."""
        return dict(self.completed)

    def _get(self, chore_id):
        """Return the chore's details dict; KeyError if the id is unknown. O(1)."""
        if chore_id not in self.chores:
            raise KeyError(f"unknown chore id: {chore_id}")
        return self.chores[chore_id]
