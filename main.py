"""RoomSplit command-line menu. Run: python main.py

This file only handles input and output. All the logic lives in the other modules.
The data is saved to roomsplit_data.json after every action and loaded at start-up.
"""
import os
from datetime import date

from chores import ChoreManager
from dates import fmt_date, parse_date
from demo_data import load_demo
from engine import CATEGORIES, RoomSplit, fmt
from graph import build_raw_graph, build_simplified_graph
from reports import bar_chart_lines, person_breakdown, sorted_category_totals
from sorting import merge_sort
from storage import load, save

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "roomsplit_data.json")


class Cancel(Exception):
    """Raised when the user backs out of a question (0 or Enter)."""


# ---------- input helpers ----------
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


def signed(cents):
    """+12.50 or -12.50"""
    return ("+" if cents >= 0 else "-") + fmt(abs(cents))


def pick_one(title, options, labels=None):
    """Show a numbered list and return the chosen option. 0 cancels.
    labels (optional) are the texts shown instead of the options themselves."""
    print(title)
    for i, shown in enumerate(labels or options, start=1):
        print(f"  {i}. {shown}")
    print("  0. Cancel")
    while True:
        text = input("Choose: ").strip()
        if text == "0":
            raise Cancel
        if text.isdecimal() and 1 <= int(text) <= len(options):
            return options[int(text) - 1]
        print(f"  Please enter a number from 0 to {len(options)}.")


def pick_many(title, options):
    """Show a numbered list; the user types numbers like 1,3. Enter = everyone, 0 = cancel.
    The result keeps the order the numbers were typed in."""
    print(title)
    for i, option in enumerate(options, start=1):
        print(f"  {i}. {option}")
    while True:
        text = input("Numbers separated by commas (Enter = everyone, 0 = cancel): ").strip()
        if text == "0":
            raise Cancel
        if text == "":
            return list(options)
        pieces = [t for t in text.replace(" ", "").split(",") if t]
        if pieces and all(t.isdecimal() and 1 <= int(t) <= len(options) for t in pieces):
            chosen = []
            for t in pieces:
                if options[int(t) - 1] not in chosen:
                    chosen.append(options[int(t) - 1])
            return chosen
        print(f"  Use numbers from 1 to {len(options)}, like 1,3")


def read_amount(prompt, default=None, maximum=None):
    """Ask until a valid amount is typed (in cents). 0 cancels. Enter gives the default
    (or cancels if there is none). An amount above maximum is not accepted."""
    while True:
        text = input(prompt).strip()
        if text == "0":
            raise Cancel
        if text == "":
            if default is not None:
                return default
            raise Cancel
        try:
            cents = parse_amount(text)
        except ValueError as e:
            print(f"  {e.args[0]}")
            continue
        if maximum is not None and cents > maximum:
            print(f"  That is more than the {fmt(maximum)} owed.")
            continue
        return cents


def read_date(prompt, default=None):
    """Ask until a valid day-month-year date is typed. Enter gives the default (or cancels); 0 cancels."""
    while True:
        text = input(prompt).strip()
        if text == "0":
            raise Cancel
        if text == "":
            if default is not None:
                return default
            raise Cancel
        try:
            return parse_date(text)
        except ValueError as e:
            print(f"  {e.args[0]}")


def read_int(prompt, what):
    while True:
        text = input(prompt).strip()
        if text == "":
            raise Cancel
        if text.isdecimal() and int(text) > 0:
            return int(text)
        print(f"  {what} must be a whole number, 1 or more")


def need_roommates(r):
    if not r.balances:
        raise ValueError("Add a roommate first (option 1)")


# ---------- menu handlers ----------
def add_roommate(r):
    name = input("Name: ").strip()
    r.add_roommate(name)
    print(f"Added {name}.")


def remove_roommate(r):
    need_roommates(r)
    name = pick_one("Who to remove?", list(r.balances))
    r.remove_roommate(name)
    print(f"Removed {name}.")


def add_expense(r):
    need_roommates(r)
    names = list(r.balances)
    payer = pick_one("Who paid?", names)
    category = pick_one("\nWhat was it for?", CATEGORIES)
    note = input("Describe it: ").strip() if category == "Other" else ""
    amount = read_amount("Amount (Enter = cancel): ")
    people = pick_many("\nWho shares this expense?", names)
    r.add_expense(payer, amount, participants=people, category=category, note=note)
    print(f"Recorded: {payer} paid {fmt(amount)} ({category}), shared by {', '.join(people)}.")


def show_balances(r):
    """Each person's total with a breakdown by category, then who pays whom."""
    if not r.balances:
        print("No roommates yet.")
        return
    print("Sort by:  1) name A-Z   2) total, biggest first   (Enter = order added)")
    choice = input("Choose: ").strip()
    rows = list(r.balances.items())
    if choice == "1":
        rows = merge_sort(rows, key=lambda p: p[0].lower())
    elif choice == "2":
        rows = merge_sort(rows, key=lambda p: p[1], reverse=True)
    elif choice != "":
        raise ValueError("Please choose 1, 2 or press Enter")

    breakdown = person_breakdown(r)
    print("\nBalances (+ is owed money, - owes money):")
    for name, total in rows:
        cats, other = breakdown[name]
        print(f"\n{name}   total {signed(total)}")
        for cat, cents in merge_sort(list(cats.items()), key=lambda p: abs(p[1]), reverse=True):
            print(f"    {cat:<18} {signed(cents)}")
        if other:
            print(f"    {'Payments settled':<18} {signed(other)}")

    payments = r.simplify()
    print("\nWho pays whom:")
    if not payments:
        print("  Everyone is settled up.")
    for debtor, creditor, amount in payments:
        print(f"  {debtor} pays {creditor} {fmt(amount)}")
    if payments:
        print(f"  {len(payments)} payment(s) clear all debts.")


def show_category_chart(r):
    pairs = sorted_category_totals(r)
    if not pairs:
        print("No expenses yet.")
        return
    print("\nSpending by category (most to least):")
    for line in bar_chart_lines(pairs):
        print("  " + line)
    print(f"  Total spent: {fmt(sum(cents for _, cents in pairs))}")


def balance_note(cents):
    """Short text about one balance, e.g. 'owes 83.75'."""
    if cents < 0:
        return f"owes {fmt(-cents)}"
    if cents > 0:
        return f"is owed {fmt(cents)}"
    return "all settled"


def settle_up(r):
    """Pick who is paying, see who they owe and how much, and pay (the full amount by default)."""
    need_roommates(r)
    names = list(r.balances)
    labels = [f"{n}  ({balance_note(r.balances[n])})" for n in names]
    payer = pick_one("Who is paying?", names, labels)

    # The amounts come from the 'who pays whom' plan, so they match the balances screen.
    owed = [(creditor, cents) for debtor, creditor, cents in r.simplify() if debtor == payer]
    if not owed:
        print(f"{payer} does not owe anyone right now.")
        return
    receivers = [creditor for creditor, _ in owed]
    full = dict(owed)
    receiver = pick_one(f"\n{payer} owes:", receivers,
                        [f"{creditor}  ({fmt(cents)})" for creditor, cents in owed])
    amount = read_amount(f"Amount to pay (Enter = {fmt(full[receiver])}, 0 = cancel): ",
                         default=full[receiver], maximum=full[receiver])
    r.settle(payer, receiver, amount)
    print(f"Recorded: {payer} paid {receiver} {fmt(amount)}.")
    if r.balances[payer] < 0:
        print(f"{payer} still owes {fmt(-r.balances[payer])} in total.")
    else:
        print(f"{payer} is all settled.")


def undo(r):
    r.undo()
    print("Last action undone.")


def show_history(r):
    if not r.history:
        print("No history yet.")
        return
    print("\nHistory (newest first):")
    for line in r.history.iter_backward():
        print(f"  - {line}")


def indent(text):
    """Indent every line of text by two spaces."""
    return "\n".join("  " + line for line in text.split("\n"))


def show_graph(r):
    """Print the debts before simplifying, then after, with both counts."""
    if not r.expenses:
        print("No expenses yet.")
        return
    raw = build_raw_graph(r.expenses)
    simple = build_simplified_graph(r.simplify())
    print("\nDebts before simplifying:")
    print(indent(raw.display() or "(none)"))
    print("\nPayments after simplifying:")
    print(indent(simple.display() or "(none)"))
    print(f"\nBefore: {raw.edge_count()} debt(s). After: {simple.edge_count()} payment(s).")
    print("(The 'before' graph counts expenses only, not settlements.)")


def load_demo_data(r):
    """Fill an empty household with sample roommates, expenses and chores."""
    load_demo(r, r.chores)
    print(f"Demo data loaded: {len(r.balances)} roommates, {len(r.expenses)} expenses.")


def reset_data(r):
    answer = input("This deletes ALL roommates, expenses and chores. Type YES to confirm: ").strip()
    if answer != "YES":
        raise Cancel
    r.__init__()
    r.chores = ChoreManager()
    print("All data deleted.")


# ---------- chores sub-menu ----------
def add_chore(r):
    need_roommates(r)
    name = input("Chore name (Enter = cancel): ").strip()
    if not name:
        raise Cancel
    people = pick_many("\nWho is in the rotation? Type the numbers in the order they take turns.",
                       list(r.balances))
    due = read_date("First due date (DD-MM-YYYY, Enter = today, 0 = cancel): ", default=date.today())
    repeat = read_int("Repeat every how many days? ", "Repeat days")
    chore_id = r.chores.add_chore(name, people, due, repeat)
    print(f"Added chore #{chore_id}: {name}. First turn: {people[0]}.")


def show_chores(r):
    """List the chores and, if the user wants, mark one as done."""
    rows = r.chores.list_chores()
    if not rows:
        print("No chores yet.")
        return
    today = date.today()
    print("\nChores:")
    for chore_id, name, assignee, due in rows:
        flag = "   OVERDUE" if due < today else ""
        print(f"  #{chore_id}  {name:<20} {assignee:<12} due {fmt_date(due)}{flag}")
    text = input("\nNumber of a chore that was done (Enter = back): ").strip()
    if text == "":
        return
    if not text.isdecimal() or int(text) not in [row[0] for row in rows]:
        raise ValueError("Enter a chore number from the list")
    done_on = read_date("Date it was done (DD-MM-YYYY, Enter = today, 0 = cancel): ", default=today)
    person, nxt, new_due = r.chores.complete_chore(int(text), done_on)
    print(f"{person} did it. Next: {nxt}, due {fmt_date(new_due)}.")


def show_overdue(r):
    as_of = read_date("Check as of (DD-MM-YYYY, Enter = today, 0 = cancel): ", default=date.today())
    rows = r.chores.get_overdue(as_of)
    if not rows:
        print("No overdue chores.")
        return
    print("\nOverdue chores:")
    for chore_id, name, assignee, due in rows:
        print(f"  #{chore_id}  {name:<20} {assignee:<12} was due {fmt_date(due)}")


def show_completed(r):
    counts = r.chores.completed_counts()
    if not counts:
        print("No chores completed yet.")
        return
    print("\nChores completed:")
    for name, count in counts.items():
        print(f"  {name:<12} {count}")


CHORE_MENU = [
    ("Add a chore", add_chore),
    ("Show chores / mark one as done", show_chores),
    ("Show overdue chores", show_overdue),
    ("Show how many chores each person did", show_completed),
]


def chores_menu(r):
    """Stays in the chores menu until the user chooses 0 (Back)."""
    while True:
        print("\n--- Chores ---")
        for i, (label, _) in enumerate(CHORE_MENU, start=1):
            print(f"  {i}. {label}")
        print("  0. Back")
        choice = input("Choose: ").strip()
        if choice == "0":
            return
        if not choice.isdecimal() or not 1 <= int(choice) <= len(CHORE_MENU):
            print("Please enter a number from the menu.")
            continue
        try:
            CHORE_MENU[int(choice) - 1][1](r)
            autosave(r)
        except Cancel:
            print("Cancelled.")
        except (ValueError, KeyError, IndexError) as e:
            print(f"Error: {e.args[0]}")


# ---------- main menu ----------
MENU = [
    ("Add a roommate", add_roommate),
    ("Remove a roommate", remove_roommate),
    ("Add an expense", add_expense),
    ("Balances and who pays whom", show_balances),
    ("Settle up", settle_up),
    ("Spending by category (chart)", show_category_chart),
    ("Undo last action", undo),
    ("View history", show_history),
    ("Chores", chores_menu),
    ("Debt graph", show_graph),
    ("Load demo data", load_demo_data),
    ("Delete all data", reset_data),
]


def show_menu():
    print("\n=== RoomSplit ===")
    for i, (label, _) in enumerate(MENU, start=1):
        print(f"  {i}. {label}")
    print("  0. Exit")


def autosave(r):
    try:
        save(r, DATA_FILE)
    except OSError as e:
        print(f"Warning: could not save your data ({e.strerror}).")


def start_up():
    """Load the saved data, or start empty if there is none (or it is damaged)."""
    try:
        r = load(DATA_FILE)
    except ValueError:
        os.replace(DATA_FILE, DATA_FILE + ".bak")
        print("The saved data file was damaged. It was kept as roomsplit_data.json.bak; starting fresh.")
        r = None
    if r is None:
        r = RoomSplit()
        r.chores = ChoreManager()
    return r


def main():
    r = start_up()
    while True:
        show_menu()
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        if not choice.isdecimal() or not 1 <= int(choice) <= len(MENU):
            print("Please enter a number from the menu.")
            continue
        try:
            MENU[int(choice) - 1][1](r)
            autosave(r)
        except Cancel:
            print("Cancelled.")
        except (ValueError, KeyError, IndexError) as e:
            print(f"Error: {e.args[0]}")


if __name__ == "__main__":
    main()
