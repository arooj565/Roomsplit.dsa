# RoomSplit

Roommate bill splitting and chore tracking, built for the DSA course project (CSC-221).

## Data structures used
| Feature | Structure |
|---|---|
| Balances | Hash map (dict) |
| Debt simplification | Two max-heaps (own implementation) |
| Undo | Stack (own implementation) |
| History log | List (to become doubly linked list) |
| Chore rotation | Circular queue (todo) |
| Overdue chores | Min-heap (todo) |
| Debt graph | Adjacency list + BFS/DFS (todo) |

## Run the tests
```
python test_engine.py
```

## Team workflow
Never commit directly to `main`. Work on your own branch and open a Pull Request.
