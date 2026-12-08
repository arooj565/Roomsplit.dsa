"""RoomSplit command-line menu. Run: python main.py

This file only handles input and output. All the logic lives in engine.py.
"""
from datetime import date
from chores import ChoreManager
from engine import RoomSplit, fmt
from sorting import merge_sort
from graph import build_raw_graph, build_simplified_graph


def parse_amount(text, allow_zero=False):
    """Turn text like '12.50' into integer cents (1250). Raises ValueError if invalid."""
    text = text.strip()
    whole, _, frac = text.partition(".")
    digits = whole + frac
    if text.count(".") > 1 or not digits or not digits.isdecimal() or len(frac) > 2:
        raise ValueError("Enter an amount like 12.50")
    cents = int(whole or 0) * 100 + int((frac + "00")[:2])
    if cents == 0 and not allow_zero:
        raise ValueError("Amount must be greater than zero")
    return cents


def resolve_name(r, typed):
    """Match typed text to an existing roommate, ignoring upper/lower case."""
    typed = typed.strip()
    for name in r.balances:
        if name.lower() == typed.lower():
            return name
    raise KeyError(f"No roommate called '{typed}'")


def pick_name(r, prompt):
    return resolve_name(r, input(prompt))


def need_roommates(r):
    if not r.balances:
        raise ValueError("Add a roommate first (option 1)")


# ---------- menu handlers ----------
def add_roommate(r):
    name = input("Name: ").strip()
    if not name:
        raise ValueError("Name can't be empty")
    if any(n.lower() == name.lower() for n in r.balances):
        raise ValueError(f"{name} already exists")
    r.add_roommate(name)
    print(f"Added {name}.")


def remove_roommate(r):
    need_roommates(r)
    name = pick_name(r, "Who to remove? ")
    r.remove_roommate(name)
    print(f"Removed {name}.")


def add_expense(r):
    need_roommates(r)
    payer = pick_name(r, "Who paid? ")
    amount = parse_amount(input("Amount: "))
    note = input("What was it for? (optional): ").strip()
    print("Split:  1) equally between everyone   2) equally between some people   3) custom amounts")
    choice = input("Choose 1-3: ").strip()

    if choice == "1":
        r.add_expense(payer, amount, note=note)
    elif choice == "2":
        typed = input("Names, separated by commas: ").split(",")
        people = [resolve_name(r, t) for t in typed if t.strip()]
        if not people:
            raise ValueError("Enter at least one name")
        r.add_expense(payer, amount, participants=people, note=note)
    elif choice == "3":
        shares = {}
        for name in r.balances:
            s = parse_amount(input(f"  Share for {name} (0 if none): "), allow_zero=True)
            if s > 0:
                shares[name] = s
        r.add_expense(payer, amount, shares=shares, note=note)
    else:
        raise ValueError("Please choose 1, 2 or 3")
    print(f"Recorded: {payer} paid {fmt(amount)}.")


def show_balances(r):
    if not r.balances:
        print("No roommates yet.")
        return
    print("Sort by:  1) name A-Z   2) amount, biggest first   (Enter = order added)")
    choice = input("Choose: ").strip()
    rows = list(r.balances.items())
    if choice == "1":
        rows = merge_sort(rows, key=lambda p: p[0].lower())
    elif choice == "2":
        rows = merge_sort(rows, key=lambda p: p[1], reverse=True)
    elif choice != "":
        raise ValueError("Please choose 1, 2 or press Enter")
    print("\nBalances (+ is owed money, - owes money):")
    for name, bal in rows:
        sign = "+" if bal >= 0 else "-"
        print(f"  {name:<12} {sign}{fmt(abs(bal))}")


def show_payments(r):
    payments = r.simplify()
    if not payments:
        print("Everyone is settled up.")
        return
    print("\nSimplified payments:")
    for debtor, creditor, amount in payments:
        print(f"  {debtor} pays {creditor} {fmt(amount)}")
    print(f"{len(payments)} payment(s) clear all debts.")


def settle_up(r):
    need_roommates(r)
    payer = pick_name(r, "Who is paying? ")
    receiver = pick_name(r, "Who receives the money? ")
    if payer == receiver:
        raise ValueError("Payer and receiver must be different people")
    amount = parse_amount(input("Amount: "))
    r.settle(payer, receiver, amount)
    print(f"Recorded: {payer} paid {receiver} {fmt(amount)}.")


def undo(r):
    r.undo()
    print("Last action undone.")


def show_history(r):
    if not r.history:
        print("No history yet.")
        return
    print("\nHistory (newest first):")
    # NOTE: when history becomes a doubly linked list (Module 6),
    # switch this to iter_backward().
    for line in r.history.iter_backward():
        print(f"  - {line}")


def coming_soon(name):
    def handler(r):
        print(f"{name} is not built yet.")
    return handler

def read_date(prompt):
    """Read a YYYY-MM-DD date from the user. Raises ValueError if invalid."""
    try:
        return date.fromisoformat(input(prompt).strip())
    except ValueError:
        raise ValueError("Enter a date like 2026-12-06") from None


def read_int(prompt, what):
    """Read a whole number from the user. Raises ValueError if invalid."""
    text = input(prompt).strip()
    if not text.isdecimal():
        raise ValueError(f"{what} must be a whole number")
    return int(text)


def chores_menu(r):
    """Chores sub-menu: add, show, complete, overdue, completed counts.

    Errors from ChoreManager (ValueError, KeyError, IndexError) are left to
    the main loop to catch and print.
    """
    print("\n--- Chores ---")
    print("  1. Add chore")
    print("  2. Show chores")
    print("  3. Complete chore")
    print("  4. Show overdue chores")
    print("  5. Show completed counts")
    choice = input("Choose 1-5: ").strip()

    if choice == "1":
        need_roommates(r)
        name = input("Chore name: ").strip()
        typed = input("Roommates in rotation order, separated by commas (blank = everyone): ")
        people = [resolve_name(r, t) for t in typed.split(",") if t.strip()]
        if not people:
            people = list(r.balances)
        due = read_date("First due date (YYYY-MM-DD): ")
        repeat = read_int("Repeat every how many days? ", "Repeat days")
        chore_id = r.chores.add_chore(name, people, due, repeat)
        print(f"Added chore #{chore_id}: {name}.")
    elif choice == "2":
        rows = r.chores.list_chores()
        if not rows:
            print("No chores yet.")
            return
        print("\nChores:")
        for chore_id, name, assignee, due in rows:
            print(f"  #{chore_id} {name:<12} {assignee:<12} due {due.isoformat()}")
    elif choice == "3":
        chore_id = read_int("Chore number: ", "Chore number")
        today = read_date("Today's date (YYYY-MM-DD): ")
        person, nxt, new_due = r.chores.complete_chore(chore_id, today)
        print(f"{person} did it. Next: {nxt}, due {new_due.isoformat()}.")
    elif choice == "4":
        today = read_date("Today's date (YYYY-MM-DD): ")
        rows = r.chores.get_overdue(today)
        if not rows:
            print("No overdue chores.")
            return
        print("\nOverdue chores:")
        for chore_id, name, assignee, due in rows:
            print(f"  #{chore_id} {name:<12} {assignee:<12} was due {due.isoformat()}")
    elif choice == "5":
        counts = r.chores.completed_counts()
        if not counts:
            print("No chores completed yet.")
            return
        print("\nChores completed:")
        for name, count in counts.items():
            print(f"  {name:<12} {count}")
    else:
        raise ValueError("Please choose 1 to 5")

def show_graph(r):
    """Print the debts before simplifying, then after, with both edge counts.

    Builds both graphs from r.expenses and r.simplify(). O(V + E).
    """
    raw = build_raw_graph(r.expenses)
    simple = build_simplified_graph(r.simplify())
    print("\nDebts before simplifying:")
    print(raw.display() or "  (none)")
    print("\nDebts after simplifying:")
    print(simple.display() or "  (none)")
    print(f"\nBefore: {raw.edge_count()} debt(s). After: {simple.edge_count()} payment(s).")


def show_graph(r):
    """Print the debts before simplifying, then after, with both edge counts.

    Builds both graphs from r.expenses and r.simplify(). O(V + E).
    """
    raw = build_raw_graph(r.expenses)
    simple = build_simplified_graph(r.simplify())
    print("\nDebts before simplifying:")
    print(raw.display() or "  (none)")
    print("\nDebts after simplifying:")
    print(simple.display() or "  (none)")
    print(f"\nBefore: {raw.edge_count()} debt(s). After: {simple.edge_count()} payment(s).")


def show_graph(r):
    """Print the debts before simplifying, then after, with both edge counts.

    Builds both graphs from r.expenses and r.simplify(). O(V + E).
    """
    raw = build_raw_graph(r.expenses)
    simple = build_simplified_graph(r.simplify())
    print("\nDebts before simplifying:")
    print(raw.display() or "  (none)")
    print("\nDebts after simplifying:")
    print(simple.display() or "  (none)")
    print(f"\nBefore: {raw.edge_count()} debt(s). After: {simple.edge_count()} payment(s).")


MENU = [
    ("Add a roommate", add_roommate),
    ("Remove a roommate", remove_roommate),
    ("Add an expense", add_expense),
    ("Show balances", show_balances),
    ("Show simplified payments (who pays whom)", show_payments),
    ("Settle up", settle_up),
    ("Undo last action", undo),
    ("View history", show_history),
    ("Chores", chores_menu),
    ("Debt graph", show_graph),
]


def show_menu():
    print("\n=== RoomSplit ===")
    for i, (label, _) in enumerate(MENU, start=1):
        print(f"  {i}. {label}")
    print("  0. Exit")


def main():
    r = RoomSplit()
    r.chores = ChoreManager()  # attach a ChoreManager to the RoomSplit instance
    while True:
        show_menu()
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        if not choice.isdecimal() or not 1 <= int(choice) <= len(MENU):
            print("Please enter a number from the menu.")
            continue
        handler = MENU[int(choice) - 1][1]
        try:
            handler(r)
        except (ValueError, KeyError, IndexError) as e:
            print(f"Error: {e.args[0]}")


if __name__ == "__main__":
    main()
