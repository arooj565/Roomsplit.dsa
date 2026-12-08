import unittest

from engine import RoomSplit
from graph import DebtGraph, build_raw_graph, build_simplified_graph

EXPENSES = [("Ali", {"Ali": 3000, "Sara": 3000, "Omar": 3000}),
            ("Sara", {"Ali": 1500, "Omar": 1500})]


class TestDebtGraph(unittest.TestCase):
    """Tests for DebtGraph and the two build functions."""

    def test_example_raw_and_simplified(self):
        """The household example gives 4 raw debts that simplify to 1 payment."""
        raw = build_raw_graph(EXPENSES)
        self.assertEqual(raw.nodes(), ["Sara", "Ali", "Omar"])
        self.assertEqual(raw.edge_count(), 4)
        self.assertEqual(raw.display(),
                         "Sara -> Ali: 30.00\nAli -> Sara: 15.00\n"
                         "Omar -> Ali: 30.00\nOmar -> Sara: 15.00")
        self.assertEqual(raw.bfs("Sara"), ["Sara", "Ali"])
        self.assertEqual(raw.bfs("Omar"), ["Omar", "Ali", "Sara"])
        self.assertEqual(raw.connected_groups(), [["Ali", "Omar", "Sara"]])
        simple = build_simplified_graph([("Omar", "Ali", 4500)])
        self.assertEqual(simple.edge_count(), 1)
        self.assertEqual(simple.display(), "Omar -> Ali: 45.00")

    def test_example_through_roomsplit(self):
        """Real RoomSplit expenses build the same graphs as the example."""
        r = RoomSplit()
        for n in ("Ali", "Sara", "Omar"):
            r.add_roommate(n)
        r.add_expense("Ali", 9000)
        r.add_expense("Sara", 3000, participants=["Ali", "Omar"])
        self.assertEqual(r.expenses, EXPENSES)
        self.assertEqual(build_raw_graph(r.expenses).edge_count(), 4)
        simple = build_simplified_graph(r.simplify())
        self.assertEqual(simple.display(), "Omar -> Ali: 45.00")

    def test_bfs_dfs_with_cycle(self):
        """bfs and dfs stop on a cycle instead of looping forever."""
        g = DebtGraph()
        g.add_edge("A", "B", 100)
        g.add_edge("B", "C", 100)
        g.add_edge("C", "A", 100)
        self.assertEqual(g.bfs("A"), ["A", "B", "C"])
        self.assertEqual(g.dfs("A"), ["A", "B", "C"])
        self.assertEqual(g.dfs("C"), ["C", "A", "B"])

    def test_bfs_and_dfs_order_differ_on_branches(self):
        """bfs goes level by level; dfs goes deep along the first neighbour."""
        g = DebtGraph()
        g.add_edge("A", "B", 1)
        g.add_edge("A", "C", 1)
        g.add_edge("B", "D", 1)
        g.add_edge("C", "D", 1)
        self.assertEqual(g.bfs("A"), ["A", "B", "C", "D"])
        self.assertEqual(g.dfs("A"), ["A", "B", "D", "C"])

    def test_two_separate_groups(self):
        """Two unconnected sets of people give two groups, ordered by first name."""
        g = DebtGraph()
        g.add_edge("Zed", "Yan", 100)
        g.add_edge("Sara", "Ali", 100)
        g.add_edge("Omar", "Sara", 100)
        self.assertEqual(g.connected_groups(), [["Ali", "Omar", "Sara"], ["Yan", "Zed"]])
        self.assertEqual(DebtGraph().connected_groups(), [])

    def test_add_edge_accumulates_and_validates(self):
        """A repeated edge adds its cents; bad input raises ValueError."""
        g = DebtGraph()
        g.add_edge("A", "B", 100)
        g.add_edge("A", "B", 250)
        self.assertEqual(g.adj["A"], [("B", 350)])
        self.assertEqual(g.edge_count(), 1)
        with self.assertRaises(ValueError):
            g.add_edge("A", "B", 0)
        with self.assertRaises(ValueError):
            g.add_edge("A", "A", 100)

    def test_unknown_start_raises_keyerror(self):
        """bfs and dfs raise KeyError for a name that is not in the graph."""
        g = build_raw_graph(EXPENSES)
        with self.assertRaises(KeyError):
            g.bfs("Nobody")
        with self.assertRaises(KeyError):
            g.dfs("Nobody")

    def test_display_no_debts_line(self):
        """A node with no edges at all is shown as '(no debts)'."""
        g = DebtGraph()
        g.add_edge("A", "B", 100)
        g.adj["C"] = []
        self.assertEqual(g.display(), "A -> B: 1.00\nC (no debts)")
        self.assertEqual(DebtGraph().display(), "")


class TestEngineExpenses(unittest.TestCase):
    """Tests for the expense record kept by RoomSplit."""

    def make(self):
        """Return a RoomSplit with roommates A and B."""
        r = RoomSplit()
        r.add_roommate("A")
        r.add_roommate("B")
        return r

    def test_undo_expense_shrinks_expenses(self):
        """Undoing an expense removes it from r.expenses and fixes balances."""
        r = self.make()
        r.add_expense("A", 1000, participants=["B"])
        r.add_expense("B", 500, shares={"A": 200, "B": 300})
        self.assertEqual(len(r.expenses), 2)
        r.undo()
        self.assertEqual(len(r.expenses), 1)
        self.assertEqual(r.expenses, [("A", {"B": 1000})])
        self.assertEqual(r.balances, {"A": 1000, "B": -1000})
        r.undo()
        self.assertEqual(r.expenses, [])

    def test_undo_settlement_keeps_expenses(self):
        """Settlements are not stored, so undoing one leaves r.expenses alone."""
        r = self.make()
        r.add_expense("A", 1000, participants=["B"])
        r.settle("B", "A", 1000)
        r.undo()
        self.assertEqual(len(r.expenses), 1)

    def test_stored_shares_are_a_copy(self):
        """Changing the caller's shares dict later does not change r.expenses."""
        r = self.make()
        shares = {"A": 300, "B": 700}
        r.add_expense("A", 1000, shares=shares)
        shares["A"] = 999
        self.assertEqual(r.expenses[0][1], {"A": 300, "B": 700})


if __name__ == "__main__":
    unittest.main()
