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

    # (payer, cents, participants or None for everyone, note)
    expenses = [
        ("Ali", 12000, None, "groceries"),
        ("Sara", 8500, None, "electricity bill"),
        ("Omar", 5000, None, "internet"),
        ("Hina", 3500, ["Ali", "Sara", "Hina"], "cleaning supplies"),
        ("Ali", 9000, ["Ali", "Omar"], "gas bill"),
        ("Sara", 4500, ["Sara", "Hina"], "water bill"),
        ("Omar", 15000, None, "groceries"),
        ("Hina", 2500, ["Hina", "Omar", "Sara"], "dish soap and sponges"),
        ("Ali", 6000, ["Ali", "Sara", "Omar"], "movie night snacks"),
    ]
    for payer, cents, participants, note in expenses:
        r.add_expense(payer, cents, participants=participants, note=note)

    if chores is not None:
        today = date.today()
        chores.add_chore("Dishes", people, today + timedelta(days=1), 1)
        chores.add_chore("Mop the floor", ["Omar", "Hina", "Ali", "Sara"],
                         today + timedelta(days=5), 7)
        chores.add_chore("Clean the bathroom", ["Sara", "Omar", "Hina", "Ali"],
                         today - timedelta(days=2), 7)   # overdue
