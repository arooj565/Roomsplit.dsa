import json
import os
import tempfile
import unittest
from datetime import date

from chores import ChoreManager
from engine import RoomSplit
from storage import load, save, to_dict


def build():
    r = RoomSplit()
    r.chores = ChoreManager()
    for n in ('Ali', 'Sara', 'Omar'):
        r.add_roommate(n)
    r.add_expense('Ali', 9000, category='Groceries', note='weekly')
    r.add_expense('Sara', 4500, participants=['Ali', 'Omar'], category='Other', note='movie')
    r.settle('Omar', 'Ali', 1000)
    r.chores.add_chore('Dishes', ['Ali', 'Sara', 'Omar'], date(2026, 12, 6), 2)
    r.chores.add_chore('Mop', ['Omar', 'Ali'], date(2026, 12, 20), 7)
    r.chores.complete_chore(1, date(2026, 12, 6))
    return r


class TestStorage(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, 'data.json')

    def tearDown(self):
        self.dir.cleanup()

    def test_round_trip(self):
        r = build()
        save(r, self.path)
        r2 = load(self.path)
        self.assertEqual(r2.balances, r.balances)
        self.assertEqual(r2.expense_log, r.expense_log)
        self.assertEqual(r2.expenses, r.expenses)
        self.assertEqual(list(r2.history.iter_forward()), list(r.history.iter_forward()))
        self.assertEqual(r2.chores.list_chores(), r.chores.list_chores())
        self.assertEqual(r2.chores.completed_counts(), r.chores.completed_counts())
        self.assertEqual(r2.simplify(), r.simplify())

    def test_chore_rotation_survives_saving(self):
        r = build()                              # Dishes was completed once, so Sara is next
        save(r, self.path)
        r2 = load(self.path)
        self.assertEqual(r2.chores.current_assignee(1), 'Sara')
        self.assertEqual(r2.chores.complete_chore(1, date(2026, 12, 8))[0], 'Sara')
        self.assertEqual(r2.chores.current_assignee(1), 'Omar')

    def test_loaded_house_keeps_working(self):
        r = build()
        save(r, self.path)
        r2 = load(self.path)
        r2.add_expense('sara', 3000, category='Water')
        r2.add_roommate('Hina')
        self.assertEqual(sum(r2.balances.values()), 0)
        self.assertEqual(len(r2.expense_log), 3)
        new_id = r2.chores.add_chore('Trash', ['Hina'], date(2027, 1, 1), 3)
        self.assertEqual(new_id, 3)

    def test_overdue_after_load(self):
        r = build()
        save(r, self.path)
        r2 = load(self.path)
        today = date(2026, 12, 25)
        self.assertEqual(r2.chores.get_overdue(today), r.chores.get_overdue(today))
        self.assertEqual(len(r2.chores.get_overdue(today)), 2)

    def test_missing_file_gives_none(self):
        self.assertIsNone(load(os.path.join(self.dir.name, 'nothing.json')))

    def test_empty_house_round_trip(self):
        r = RoomSplit()
        r.chores = ChoreManager()
        save(r, self.path)
        r2 = load(self.path)
        self.assertEqual(r2.balances, {})
        self.assertEqual(r2.chores.list_chores(), [])

    def test_damaged_file_raises_valueerror(self):
        with open(self.path, 'w') as f:
            f.write('{ this is not json')
        with self.assertRaises(ValueError):
            load(self.path)
        with open(self.path, 'w') as f:
            json.dump({'version': 1, 'balances': {}}, f)       # missing keys
        with self.assertRaises(ValueError):
            load(self.path)

    def test_save_leaves_no_temp_file(self):
        save(build(), self.path)
        self.assertEqual(os.listdir(self.dir.name), ['data.json'])

    def test_saving_does_not_disturb_the_chore_queue(self):
        r = build()
        before = r.chores.list_chores()
        to_dict(r)
        to_dict(r)
        self.assertEqual(r.chores.list_chores(), before)


if __name__ == '__main__':
    unittest.main()
