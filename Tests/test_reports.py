import random
import unittest
from engine import RoomSplit
from reports import category_totals, sorted_category_totals, person_breakdown, bar_chart_lines


def sample():
    r = RoomSplit()
    for n in ('Ali', 'Sara', 'Omar'):
        r.add_roommate(n)
    r.add_expense('Ali', 9000, category='Groceries')
    r.add_expense('Sara', 3000, category='Electricity')
    r.add_expense('Omar', 6000, category='Groceries', participants=['Omar', 'Ali'])
    r.add_expense('Ali', 1200, category='Gas')
    return r


class TestReports(unittest.TestCase):
    def test_category_totals(self):
        self.assertEqual(category_totals(sample()),
                         {'Groceries': 15000, 'Electricity': 3000, 'Gas': 1200})

    def test_sorted_most_expensive_first(self):
        self.assertEqual(sorted_category_totals(sample()),
                         [('Groceries', 15000), ('Electricity', 3000), ('Gas', 1200)])

    def test_empty(self):
        r = RoomSplit()
        self.assertEqual(category_totals(r), {})
        self.assertEqual(sorted_category_totals(r), [])
        self.assertEqual(bar_chart_lines([]), [])

    def test_breakdown_adds_up_to_balance(self):
        r = sample()
        for name, (cats, other) in person_breakdown(r).items():
            self.assertEqual(sum(cats.values()) + other, r.balances[name])
            self.assertEqual(other, 0)          # no settlements yet

    def test_breakdown_values(self):
        cats, other = person_breakdown(sample())['Ali']
        # Groceries: paid 9000, share 3000 -> +6000; then 6000 shared with Omar -> share 3000 -> -3000
        self.assertEqual(cats['Groceries'], 6000 - 3000)
        self.assertEqual(cats['Electricity'], -1000)
        self.assertEqual(cats['Gas'], 1200 - 400)

    def test_settlement_shows_as_other(self):
        r = sample()
        r.settle('Omar', 'Ali', 1000)
        cats, other = person_breakdown(r)['Omar']
        self.assertEqual(other, 1000)
        self.assertEqual(sum(cats.values()) + other, r.balances['Omar'])

    def test_random_households_always_add_up(self):
        for _ in range(100):
            names = [f'P{i}' for i in range(random.randint(2, 6))]
            r = RoomSplit()
            for n in names:
                r.add_roommate(n)
            for _ in range(random.randint(1, 15)):
                r.add_expense(random.choice(names), random.randint(1, 30000),
                              participants=random.sample(names, random.randint(1, len(names))),
                              category=random.choice(['Gas', 'Water', 'Other']))
            for _ in range(random.randint(0, 3)):
                a, b = random.sample(names, 2)
                r.settle(a, b, random.randint(1, 5000))
            for name, (cats, other) in person_breakdown(r).items():
                self.assertEqual(sum(cats.values()) + other, r.balances[name])

    def test_removed_roommate_does_not_break_breakdown(self):
        r = RoomSplit()
        r.add_roommate('Ali'); r.add_roommate('Sara')
        r.add_expense('Ali', 1000, participants=['Sara'])
        r.settle('Sara', 'Ali', 1000)
        r.remove_roommate('Sara')
        cats, other = person_breakdown(r)['Ali']
        self.assertEqual(sum(cats.values()) + other, r.balances['Ali'])

    def test_bar_chart(self):
        lines = bar_chart_lines([('Groceries', 15000), ('Gas', 1500)], width=20)
        self.assertEqual(lines[0], 'Groceries | ' + '#' * 20 + ' 150.00 (91%)')
        self.assertEqual(lines[1], 'Gas       | ' + '#' * 2 + ' 15.00 (9%)')

    def test_tiny_amount_still_gets_a_bar(self):
        lines = bar_chart_lines([('Big', 100000), ('Tiny', 1)], width=10)
        self.assertIn('| # ', lines[1])


if __name__ == '__main__':
    unittest.main()
