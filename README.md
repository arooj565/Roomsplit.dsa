# RoomSplit

A command-line app that helps roommates split bills, settle debts and share chores.
Built for the Data Structures and Algorithms course project (CSC-221, Bahria University Lahore Campus).

## Problem statement
Roommates who share bills usually track them in a chat or on paper. Everyone pays for different things,
so debts criss-cross: in our sample household, 12 separate debts between 4 people. Nobody is sure who
owes whom, and chores are handed out unfairly. RoomSplit records every expense, works out the smallest
set of payments that clears all debts (3 payments instead of 12 in the sample), and rotates chores fairly.

## What it does
- Add and remove roommates (names are not case sensitive).
- Record expenses by category (groceries, electricity, gas, ...) and split them between the people you choose.
- See each person's balance with a breakdown by category, and the smallest set of payments that clears all debts.
- Settle up (it shows who you owe and how much), undo the last action, view the history.
- Chart of spending by category, from the most to the least expensive.
- Chores that rotate fairly between roommates, with overdue tracking.
- Debt graph: every debt before simplifying, and the payments after.
- Everything is saved automatically to `roomsplit_data.json` and loaded again when the program starts.

## Run it
```
python main.py
```
Run all the tests from the project folder:
```
python -m unittest discover -s tests
```

## Data structures and algorithms used
| Feature | Structure or algorithm | File | Time | Space |
|---|---|---|---|---|
| Balances | Hash table (Python dict), name to cents | `engine.py` | O(1) to read or update a balance; matching a typed name ignoring case scans the n names, O(n) | O(n) for n roommates |
| Debt simplification | Two max-heaps, greedy matching | `ds.py`, `engine.py` | O(n log n), at most n-1 payments | O(n) |
| Undo | Stack | `ds.py` | O(1) push and pop | O(k) for k actions this run |
| History log | Doubly linked list | `linked_list.py` | O(1) add, O(h) to view | O(h) for h entries |
| Chore rotation | Circular queue | `circular_queue.py`, `chores.py` | O(1) per turn | O(m) for m people in a chore |
| Overdue chores | Min-heap with lazy deletion | `min_heap.py`, `chores.py` | O(log c) per change | O(c) plus stale entries |
| Debt graph | Adjacency list; BFS with a queue, DFS with a stack, connected groups | `graph.py` | O(V + E) | O(V + E) |
| Sorted balances, category chart | Merge sort (recursive) | `sorting.py`, `reports.py` | O(n log n) | O(n) extra |
| Saving and loading | JSON file | `storage.py` | O(N) for N saved items | O(N) |

n = roommates, c = chores, V = people in the graph, E = debts, h = history entries.

All data structures and the sorting algorithm are written by hand (no `heapq`, `deque` or built-in sorting in the program code).

## Files
| File | What it contains |
|---|---|
| `main.py` | The text menu |
| `engine.py` | Roommates, expenses, settlements, debt simplification, undo |
| `chores.py` | Chore rotation and overdue tracking |
| `graph.py` | Debt graph |
| `reports.py` | Spending by category, per-person breakdown, text bar chart |
| `storage.py` | Saving and loading the JSON file |
| `dates.py` | Reading and showing dates as day-month-year |
| `ds.py`, `circular_queue.py`, `min_heap.py`, `linked_list.py`, `sorting.py` | The hand-written data structures and merge sort |
| `demo_data.py`, `demo.py` | Sample household and a small demo script |
| `tests/` | Unit tests |

## Notes
- Money is stored as whole cents, so there are no rounding errors.
- Undo works for the current run only; it is not saved to the file.
- A chore's rotation is fixed when the chore is created; roommates added later are not added to it.

## Team workflow
Never commit directly to `main`. Work on your own branch and open a Pull Request.
