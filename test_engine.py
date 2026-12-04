import random
import unittest
from ds import MaxHeap, Stack
from engine import RoomSplit


class TestDS(unittest.TestCase):
    def test_heap_sorts_descending(self):
        h, data = MaxHeap(), [random.randint(0, 1000) for _ in range(500)]
        for x in data:
            h.push(x)
        self.assertEqual([h.pop() for _ in range(len(data))], sorted(data, reverse=True))

    def test_stack_lifo(self):
        s = Stack()
        for i in range(3):
            s.push(i)
        self.assertEqual([s.pop(), s.pop(), s.pop()], [2, 1, 0])
        with self.assertRaises(IndexError):
            s.pop()


class TestEngine(unittest.TestCase):
    def make(self, *names):
        r = RoomSplit()
        for n in names:
            r.add_roommate(n)
        return r

    def test_equal_split_cents_edge_case(self):
        r = self.make("A", "B", "C")
        r.add_expense("A", 100)            # 1.00 split 3 ways
        self.assertEqual(sum(r.balances.values()), 0)
        self.assertEqual(r.balances["A"], 100 - 34)
        self.assertEqual(r.balances["B"], -33)

    def test_custom_split(self):
        r = self.make("A", "B")
        r.add_expense("A", 1000, shares={"A": 300, "B": 700})
        self.assertEqual(r.balances, {"A": 700, "B": -700})

    def test_simplify_chain(self):
        # A paid for B, B paid for C -> should collapse to fewer payments
        r = self.make("A", "B", "C")
        r.add_expense("A", 1000, participants=["B"])
        r.add_expense("B", 1000, participants=["C"])
        pays = r.simplify()
        self.assertEqual(pays, [("C", "A", 1000)])

    def test_settle_and_undo(self):
        r = self.make("A", "B")
        r.add_expense("A", 1000, participants=["B"])
        r.settle("B", "A", 1000)
        self.assertEqual(r.balances, {"A": 0, "B": 0})
        r.undo()
        self.assertEqual(r.balances, {"A": 1000, "B": -1000})

    def test_simplify_random_zeroes_everything(self):
        for _ in range(200):
            n = random.randint(2, 12)
            names = [f"P{i}" for i in range(n)]
            r = self.make(*names)
            for _ in range(random.randint(1, 30)):
                payer = random.choice(names)
                parts = random.sample(names, random.randint(1, n))
                r.add_expense(payer, random.randint(1, 50000), participants=parts)
            pays = r.simplify()
            self.assertLessEqual(len(pays), n - 1)
            for d, c, x in pays:
                r.settle(d, c, x)
            self.assertTrue(all(b == 0 for b in r.balances.values()))

    def test_remove_requires_zero_balance(self):
        r = self.make("A", "B")
        r.add_expense("A", 500, participants=["B"])
        with self.assertRaises(ValueError):
            r.remove_roommate("B")


if __name__ == "__main__":
    unittest.main()
