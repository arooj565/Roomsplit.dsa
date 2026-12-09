"""RoomSplit core engine. No print() or input() in here, so the CLI and any
GUI can both sit on top of it.

All money is stored as integer cents to avoid floating-point errors.
Balance convention: positive = is owed money, negative = owes money.
Names are matched ignoring upper/lower case; the spelling used when the
roommate was added is the one that is stored and shown.
"""
from ds import Stack, MaxHeap
from linked_list import DoublyLinkedList

CATEGORIES = ["Groceries", "Electricity", "Gas", "Water", "Internet",
              "Rent", "Petrol", "Cleaning supplies", "Other"]


class RoomSplit:
    def __init__(self):
        self.balances = {}                  # hash map: name -> net balance (cents)
        self.undo_stack = Stack()           # stack of actions for undo
        self.history = DoublyLinkedList()   # log of what happened
        self.expenses = []                  # (payer, shares) of each expense, used by the debt graph
        self.expense_log = []               # full record of each expense, incl. category

    # ---------- roommates ----------
    def add_roommate(self, name):
        name = name.strip()
        if not name:
            raise ValueError("name can't be empty")
        if self._find(name) is not None:
            raise ValueError(f"{name} already exists")
        self.balances[name] = 0
        self.undo_stack.push(("add_roommate", name))
        self.history.append(f"Added roommate {name}")

    def remove_roommate(self, name):
        name = self._canon(name)
        if self.balances[name] != 0:
            raise ValueError(f"{name} still has a non-zero balance; settle first")
        del self.balances[name]
        self.undo_stack.push(("remove_roommate", name))
        self.history.append(f"Removed roommate {name}")

    # ---------- expenses ----------
    @staticmethod
    def split_equal(amount, people):
        """Split amount (cents) among people; leftover cents go to the first few."""
        n = len(people)
        base, extra = divmod(amount, n)
        return {p: base + (1 if i < extra else 0) for i, p in enumerate(people)}

    def add_expense(self, payer, amount, participants=None, shares=None, note="", category="Other"):
        """amount in cents. Equal split among participants (default: everyone),
        or custom `shares` {name: cents} that must sum to amount."""
        payer = self._canon(payer)
        if amount <= 0:
            raise ValueError("amount must be positive")
        category = self._canon_category(category)
        if shares is None:
            names = list(participants) if participants else list(self.balances)
            if not names:
                raise ValueError("no one to split between")
            people = []
            for p in names:
                p = self._canon(p)
                if p not in people:
                    people.append(p)
            shares = self.split_equal(amount, people)
        else:
            shares = {self._canon(p): s for p, s in shares.items()}
            if sum(shares.values()) != amount:
                raise ValueError("custom shares must add up to the amount")

        deltas = {payer: amount}
        for p, s in shares.items():
            deltas[p] = deltas.get(p, 0) - s
        self._apply(deltas)
        self.expenses.append((payer, dict(shares)))
        self.expense_log.append({"payer": payer, "amount": amount, "category": category,
                                 "note": note, "shares": dict(shares)})
        self.undo_stack.push(("expense", deltas))
        label = category if category != "Other" else ""
        if note:
            label = f"{label} - {note}" if label else note
        self.history.append(f"{payer} paid {fmt(amount)} {label}".strip())

    def settle(self, payer, receiver, amount):
        """payer hands receiver `amount` cents in real life."""
        payer = self._canon(payer)
        receiver = self._canon(receiver)
        if amount <= 0:
            raise ValueError("amount must be positive")
        deltas = {payer: amount, receiver: -amount}
        self._apply(deltas)
        self.undo_stack.push(("deltas", deltas))
        self.history.append(f"{payer} paid {receiver} {fmt(amount)} (settlement)")

    # ---------- debt simplification ----------
    def simplify(self):
        """Greedy min-cash-flow with two max-heaps. O(n log n), at most n-1 payments.
        Returns list of (debtor, creditor, cents). Does not change balances."""
        creditors, debtors = MaxHeap(), MaxHeap()
        for name, bal in self.balances.items():
            if bal > 0:
                creditors.push((bal, name))
            elif bal < 0:
                debtors.push((-bal, name))

        payments = []
        while not creditors.is_empty() and not debtors.is_empty():
            c_amt, c = creditors.pop()
            d_amt, d = debtors.pop()
            x = min(c_amt, d_amt)
            payments.append((d, c, x))
            if c_amt > x:
                creditors.push((c_amt - x, c))
            if d_amt > x:
                debtors.push((d_amt - x, d))
        return payments

    # ---------- undo ----------
    def undo(self):
        if self.undo_stack.is_empty():
            raise IndexError("nothing to undo")
        kind, data = self.undo_stack.pop()
        if kind in ("deltas", "expense"):
            self._apply({p: -d for p, d in data.items()})
            if kind == "expense":
                self.expenses.pop()
                self.expense_log.pop()
        elif kind == "add_roommate":
            del self.balances[data]
        elif kind == "remove_roommate":
            self.balances[data] = 0
        self.history.append(f"Undid last action ({kind})")

    # ---------- helpers ----------
    def _apply(self, deltas):
        for p, d in deltas.items():
            self.balances[p] += d

    def _find(self, name):
        """The stored spelling of a roommate's name (ignoring case), or None."""
        key = name.strip().lower()
        for existing in self.balances:
            if existing.lower() == key:
                return existing
        return None

    def _canon(self, name):
        found = self._find(name)
        if found is None:
            raise KeyError(f"unknown roommate: {name}")
        return found

    def _require(self, name):
        self._canon(name)

    @staticmethod
    def _canon_category(category):
        key = (category or "Other").strip().lower()
        for known in CATEGORIES:
            if known.lower() == key:
                return known
        raise ValueError(f"unknown category: {category}")


def fmt(cents):
    return f"{cents // 100}.{cents % 100:02d}"
