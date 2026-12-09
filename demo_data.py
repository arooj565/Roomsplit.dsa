"""Demo data: fills an empty RoomSplit with a realistic household. No print()/input()."""
from datetime import date, timedelta


def load_demo(r, chores=None):
    """Fill r (a RoomSplit) with 4 roommates and 9 expenses; no settlements.

    If chores (a ChoreManager) is given, also add 3 chores: one overdue and
    two due in the future. Raises ValueError if r already has roommates.
    """
    if r.balances:
        raise ValueError("Demo data can only be loaded into an empty household")

    people = ["Ali", "Sara", "Omar", "Hina"]
    for person in people:
        r.add_roommate(person)

    # (payer, cents, participants or None for everyone, category, note)
    expenses = [
        ("Ali", 12000, None, "Groceries", "weekly shopping"),
        ("Sara", 8500, None, "Electricity", "monthly bill"),
        ("Omar", 5000, None, "Internet", ""),
        ("Hina", 3500, ["Ali", "Sara", "Hina"], "Cleaning supplies", ""),
        ("Ali", 9000, ["Ali", "Omar"], "Gas", ""),
        ("Sara", 4500, ["Sara", "Hina"], "Water", ""),
        ("Omar", 15000, None, "Groceries", ""),
        ("Hina", 2500, ["Hina", "Omar", "Sara"], "Cleaning supplies", "dish soap and sponges"),
        ("Ali", 6000, ["Ali", "Sara", "Omar"], "Other", "movie night snacks"),
    ]
    for payer, cents, participants, category, note in expenses:
        r.add_expense(payer, cents, participants=participants, category=category, note=note)

    if chores is not None:
        today = date.today()
        chores.add_chore("Dishes", people, today + timedelta(days=1), 1)
        chores.add_chore("Mop the floor", ["Omar", "Hina", "Ali", "Sara"],
                         today + timedelta(days=5), 7)
        chores.add_chore("Clean the bathroom", ["Sara", "Omar", "Hina", "Ali"],
                         today - timedelta(days=2), 7)   # overdue
