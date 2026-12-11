"""Save and load the whole RoomSplit state as a JSON file. No print()/input() here.

Saved: roommates and balances, every expense (with category), the history log,
the chores (rotation order, due date, repeat) and completed counts.
Not saved: the undo stack, so undo only works for actions in the current run.
"""
import json
import os
from datetime import date

from chores import ChoreManager
from engine import RoomSplit
from sorting import merge_sort

VERSION = 1


def _queue_order(queue):
    """Front-to-back list of a chore's rotation queue, leaving the queue unchanged."""
    if hasattr(queue, "to_list"):
        return list(queue.to_list())
    order = []
    for _ in range(len(queue)):
        person = queue.dequeue()
        order.append(person)
        queue.enqueue(person)
    return order


def to_dict(r):
    """Turn a RoomSplit (with its .chores) into plain data that json can write. O(n + E + c)."""
    chores = []
    completed = {}
    manager = getattr(r, "chores", None)
    if manager is not None:
        for chore_id, _, _, _ in manager.list_chores():
            chore = manager.chores[chore_id]
            chores.append({
                "id": chore_id,
                "name": chore["name"],
                "order": _queue_order(chore["queue"]),
                "due": chore["due"].isoformat(),
                "repeat": chore["repeat"],
            })
        completed = manager.completed_counts()
    return {
        "version": VERSION,
        "balances": dict(r.balances),
        "expense_log": [dict(rec, shares=dict(rec["shares"])) for rec in r.expense_log],
        "history": list(r.history.iter_forward()),
        "chores": chores,
        "completed": completed,
    }


def from_dict(data):
    """Rebuild a RoomSplit (with .chores) from saved data. Raises ValueError if damaged."""
    try:
        r = RoomSplit()
        r.balances = {str(name): int(cents) for name, cents in data["balances"].items()}
        r.expense_log = [
            {"payer": rec["payer"], "amount": int(rec["amount"]), "category": rec["category"],
             "note": rec["note"], "shares": {p: int(s) for p, s in rec["shares"].items()}}
            for rec in data["expense_log"]
        ]
        r.expenses = [(rec["payer"], dict(rec["shares"])) for rec in r.expense_log]
        for line in data["history"]:
            r.history.append(str(line))
        manager = ChoreManager()
        for chore in merge_sort(data["chores"], key=lambda c: c["id"]):
            new_id = manager.add_chore(chore["name"], chore["order"],
                                       date.fromisoformat(chore["due"]), int(chore["repeat"]))
            if new_id != chore["id"]:
                raise ValueError("chore numbers do not match")
        manager.completed = {str(n): int(c) for n, c in data["completed"].items()}
        r.chores = manager
        return r
    except (KeyError, TypeError, AttributeError) as e:
        raise ValueError(f"saved data is damaged ({e})") from None


def save(r, path):
    """Write the state to path. Writes a temporary file first so a crash cannot wreck the old one."""
    temp = path + ".tmp"
    with open(temp, "w", encoding="utf-8") as f:
        json.dump(to_dict(r), f, indent=2)
    os.replace(temp, path)


def load(path):
    """Return the saved RoomSplit, or None if there is no file. ValueError if the file is damaged."""
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        data = json.load(f)      # a bad file raises json.JSONDecodeError, which is a ValueError
    return from_dict(data)
