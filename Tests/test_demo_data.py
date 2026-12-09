import unittest
from datetime import date
from engine import RoomSplit
from demo_data import load_demo

try:
    from chores import ChoreManager
except ImportError:
    ChoreManager = None


class TestDemoData(unittest.TestCase):
    def test_four_roommates_and_balances_sum_to_zero(self):
        r = RoomSplit()
        load_demo(r)
        self.assertEqual(list(r.balances), ['Ali', 'Sara', 'Omar', 'Hina'])
        self.assertEqual(sum(r.balances.values()), 0)

    def test_expense_count_and_no_settlements(self):
        r = RoomSplit()
        load_demo(r)
        lines = list(r.history.iter_forward())        
        expenses = [line for line in lines if ' paid ' in line]
        self.assertTrue(8 <= len(expenses) <= 10)
        self.assertFalse(any('settlement' in line for line in lines))

    def test_simplify_at_most_three_and_clears_balances(self):
        r = RoomSplit()
        load_demo(r)
        payments = r.simplify()
        self.assertLessEqual(len(payments), 3)
        for debtor, creditor, cents in payments:
            r.settle(debtor, creditor, cents)
        self.assertTrue(all(b == 0 for b in r.balances.values()))

    def test_loading_twice_raises(self):
        r = RoomSplit()
        load_demo(r)
        with self.assertRaises(ValueError):
            load_demo(r)

    @unittest.skipUnless(ChoreManager, 'chores.py is not available')
    def test_chores_one_overdue(self):
        r = RoomSplit()
        cm = ChoreManager()
        load_demo(r, cm)
        self.assertEqual(len(cm.list_chores()), 3)
        overdue = cm.get_overdue(date.today())
        self.assertEqual(len(overdue), 1)
        self.assertEqual(overdue[0][1], 'Clean the bathroom')


if __name__ == '__main__':
    unittest.main()
