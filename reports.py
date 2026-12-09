"""Reports for RoomSplit: spending by category, per-person breakdown, text bar chart.
No print() or input() here; these functions return data or lines of text.
"""
from engine import fmt
from sorting import merge_sort


def category_totals(r):
    """{category: total cents spent}, in the order categories first appear. O(E)."""
    totals = {}
    for record in r.expense_log:
        cat = record["category"]
        totals[cat] = totals.get(cat, 0) + record["amount"]
    return totals


def sorted_category_totals(r):
    """(category, cents) pairs, most expensive first, using our merge sort. O(E + k log k)."""
    return merge_sort(list(category_totals(r).items()), key=lambda p: p[1], reverse=True)


def person_breakdown(r):
    """For each roommate: ({category: net cents}, other cents).

    Net per category = what the person paid minus their share. 'other' is whatever
    is left to reach their balance (settlement payments), so the category numbers
    plus 'other' always add up to the balance. O(E * k).
    """
    nets = {name: {} for name in r.balances}
    for record in r.expense_log:
        cat = record["category"]
        payer = record["payer"]
        if payer in nets:
            nets[payer][cat] = nets[payer].get(cat, 0) + record["amount"]
        for person, share in record["shares"].items():
            if person in nets:
                nets[person][cat] = nets[person].get(cat, 0) - share
    result = {}
    for name, cats in nets.items():
        cats = {c: v for c, v in cats.items() if v != 0}
        result[name] = (cats, r.balances[name] - sum(cats.values()))
    return result


def bar_chart_lines(pairs, width=30):
    """Text bar chart lines for (label, cents) pairs, in the order given. O(k)."""
    if not pairs:
        return []
    biggest = max(cents for _, cents in pairs)
    total = sum(cents for _, cents in pairs)
    label_width = max(len(label) for label, _ in pairs)
    lines = []
    for label, cents in pairs:
        bar = "#" * max(1, round(cents * width / biggest))
        percent = round(cents * 100 / total)
        lines.append(f"{label:<{label_width}} | {bar} {fmt(cents)} ({percent}%)")
    return lines
