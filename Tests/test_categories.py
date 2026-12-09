import unittest
from engine import RoomSplit, CATEGORIES


def house(*names):
    r = RoomSplit()
    for n in names:
        r.add_roommate(n)
    return r


class TestNamesIgnoreCase(unittest.TestCase):
    def test_lowercase_name_is_recognised(self):
        r = house('Ali', 'Sara')
        r.add_expense('ali', 1000, participants=['SARA', 'aLi'])
        self.assertEqual(r.balances, {'Ali': 500, 'Sara': -500})

    def test_duplicate_name_with_different_case_rejected(self):
        r = house('Ali')
        with self.assertRaises(ValueError):
            r.add_roommate('ALI')
        with self.assertRaises(ValueError):
            r.add_roommate('  ali ')

    def test_settle_and_remove_ignore_case(self):
        r = house('Ali', 'Sara')
        r.add_expense('Ali', 1000, participants=['Sara'])
        r.settle('sara', 'ALI', 1000)
        self.assertEqual(r.balances, {'Ali': 0, 'Sara': 0})
        r.remove_roommate('SARA')
        self.assertEqual(list(r.balances), ['Ali'])

    def test_stored_spelling_is_the_original(self):
        r = house('Ali')
        r.add_expense('aLI', 500)
        self.assertEqual(r.expense_log[0]['payer'], 'Ali')

    def test_unknown_name_still_raises_keyerror(self):
        r = house('Ali')
        with self.assertRaises(KeyError):
            r.add_expense('Nobody', 500)

    def test_empty_name_rejected(self):
        with self.assertRaises(ValueError):
            RoomSplit().add_roommate('   ')

    def test_repeated_participant_is_not_charged_twice(self):
        r = house('Ali', 'Sara')
        r.add_expense('Ali', 1000, participants=['Sara', 'sara'])
        self.assertEqual(sum(r.balances.values()), 0)
        self.assertEqual(r.balances['Sara'], -1000)


class TestCategories(unittest.TestCase):
    def test_category_is_stored_and_matched_ignoring_case(self):
        r = house('Ali', 'Sara')
        r.add_expense('Ali', 1000, category='groceries')
        self.assertEqual(r.expense_log[0]['category'], 'Groceries')

    def test_default_category_is_other(self):
        r = house('Ali')
        r.add_expense('Ali', 1000)
        self.assertEqual(r.expense_log[0]['category'], 'Other')

    def test_unknown_category_rejected(self):
        r = house('Ali')
        with self.assertRaises(ValueError):
            r.add_expense('Ali', 1000, category='Spaceships')
        self.assertEqual(r.expense_log, [])
        self.assertEqual(r.balances['Ali'], 0)

    def test_all_listed_categories_work(self):
        r = house('Ali')
        for c in CATEGORIES:
            r.add_expense('Ali', 100, category=c)
        self.assertEqual(len(r.expense_log), len(CATEGORIES))

    def test_undo_removes_the_log_entry(self):
        r = house('Ali', 'Sara')
        r.add_expense('Ali', 1000, category='Gas')
        r.add_expense('Sara', 500, category='Water')
        r.undo()
        self.assertEqual([x['category'] for x in r.expense_log], ['Gas'])
        self.assertEqual(len(r.expenses), 1)

    def test_history_text(self):
        r = house('Ali')
        r.add_expense('Ali', 1000)
        r.add_expense('Ali', 1000, note='lunch')
        r.add_expense('Ali', 1000, category='Gas')
        r.add_expense('Ali', 1000, category='Gas', note='refill')
        lines = list(r.history.iter_forward())[1:]
        self.assertEqual(lines, ['Ali paid 10.00', 'Ali paid 10.00 lunch',
                                 'Ali paid 10.00 Gas', 'Ali paid 10.00 Gas - refill'])


if __name__ == '__main__':
    unittest.main()
