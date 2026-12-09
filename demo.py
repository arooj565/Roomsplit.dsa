"""Quick demo of the RoomSplit engine. Run: python demo.py"""
from engine import RoomSplit, fmt

r = RoomSplit()
for name in ["Ali", "Sara", "Omar"]:
    r.add_roommate(name)

r.add_expense("Ali", 9000, note="groceries")             # 90.00 split 3 ways
r.add_expense("Sara", 4500, participants=["Ali", "Omar"], note="internet")
r.add_expense("Omar", 6000, note="electricity")

print("Balances (+ is owed money, - owes money):")
for name, bal in r.balances.items():
    print(f"  {name}: {'+' if bal >= 0 else '-'}{fmt(abs(bal))}")

print("\nSimplified payments:")
for debtor, creditor, amount in r.simplify():
    print(f"  {debtor} pays {creditor} {fmt(amount)}")

print("\nHistory:")
for line in r.history.iter_forward():
    print(" ", line)
