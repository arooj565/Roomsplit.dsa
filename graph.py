"""Debt graph: who owes whom, before and after simplification.

No print() or input() here; display() returns text. Edge A -> B means
'A owes B' (amount in integer cents).
"""
from circular_queue import CircularQueue
from ds import Stack
from engine import fmt


def _name_key(name):
    """Sort key for names: case-insensitive, then exact text. O(len(name))."""
    return (name.lower(), name)


def _merge_sort_names(names):
    """Return a new list of names sorted A-Z (hand-written merge sort). O(k log k)."""
    if len(names) <= 1:
        return list(names)
    mid = len(names) // 2
    left = _merge_sort_names(names[:mid])
    right = _merge_sort_names(names[mid:])
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if _name_key(right[j]) < _name_key(left[i]):
            merged.append(right[j])
            j += 1
        else:
            merged.append(left[i])
            i += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


class DebtGraph:
    """Directed, weighted graph stored as an adjacency list in a dict.

    adj maps name -> list of (creditor_name, cents) in the order the edges were
    added. add_edge is O(degree); nodes and edge_count are O(V); bfs, dfs and
    display are O(V + E); connected_groups is O(V + E + V log V) because it
    sorts the names once.
    """

    def __init__(self):
        """Create an empty graph. O(1)."""
        self.adj = {}

    def add_edge(self, debtor, creditor, cents):
        """Add 'debtor owes creditor cents'; add to the edge if it exists.

        Creates both nodes if needed. ValueError if cents is not a positive
        integer or debtor and creditor are the same person. O(degree).
        """
        if not isinstance(cents, int) or isinstance(cents, bool) or cents <= 0:
            raise ValueError("cents must be a positive integer")
        if debtor == creditor:
            raise ValueError("a person cannot owe themselves")
        if debtor not in self.adj:
            self.adj[debtor] = []
        if creditor not in self.adj:
            self.adj[creditor] = []
        edges = self.adj[debtor]
        for i in range(len(edges)):
            if edges[i][0] == creditor:
                edges[i] = (creditor, edges[i][1] + cents)
                return
        edges.append((creditor, cents))

    def nodes(self):
        """Return the names in the order they were first added. O(V)."""
        return list(self.adj)

    def edge_count(self):
        """Return the total number of edges. O(V)."""
        total = 0
        for edges in self.adj.values():
            total += len(edges)
        return total

    def bfs(self, start):
        """Breadth-first visit order from start, following edge direction.

        Uses a CircularQueue of capacity V (each node is queued once because
        it is marked when queued). KeyError if start is unknown. O(V + E).
        """
        self._require(start)
        queue = CircularQueue(len(self.adj))
        visited = {start}
        order = []
        queue.enqueue(start)
        while not queue.is_empty():
            node = queue.dequeue()
            order.append(node)
            for neighbour, _ in self.adj[node]:
                if neighbour not in visited:
                    visited.add(neighbour)
                    queue.enqueue(neighbour)
        return order

    def dfs(self, start):
        """Depth-first visit order from start, following edge direction.

        Iterative with a Stack: neighbours are pushed in reverse so the first
        one is visited first, and a node is marked visited when popped.
        KeyError if start is unknown. O(V + E).
        """
        self._require(start)
        stack = Stack()
        visited = set()
        order = []
        stack.push(start)
        while not stack.is_empty():
            node = stack.pop()
            if node in visited:
                continue
            visited.add(node)
            order.append(node)
            edges = self.adj[node]
            for i in range(len(edges) - 1, -1, -1):
                if edges[i][0] not in visited:
                    stack.push(edges[i][0])
        return order

    def connected_groups(self):
        """Return groups of people linked by any debt (edges treated as two-way).

        Each group is a list of names sorted A-Z and the groups are ordered by
        their first name. Builds two-way neighbour lists, labels each node by a
        stack-based flood fill that starts from names in sorted order, then
        collects names group by group. O(V + E + V log V).
        """
        neighbours = {name: [] for name in self.adj}
        for name, edges in self.adj.items():
            for other, _ in edges:
                neighbours[name].append(other)
                neighbours[other].append(name)
        label = {}
        group_count = 0
        ordered = _merge_sort_names(list(self.adj))
        for name in ordered:
            if name in label:
                continue
            label[name] = group_count
            stack = Stack()
            stack.push(name)
            while not stack.is_empty():
                node = stack.pop()
                for other in neighbours[node]:
                    if other not in label:
                        label[other] = group_count
                        stack.push(other)
            group_count += 1
        groups = [[] for _ in range(group_count)]
        for name in ordered:
            groups[label[name]].append(name)
        return groups

    def display(self):
        """Return the graph as text (does not print). O(V + E).

        One line per edge like 'Omar -> Ali: 45.00' in node order, and
        'Name (no debts)' for a node with no edges at all.
        """
        has_incoming = set()
        for edges in self.adj.values():
            for other, _ in edges:
                has_incoming.add(other)
        lines = []
        for name, edges in self.adj.items():
            if not edges and name not in has_incoming:
                lines.append(f"{name} (no debts)")
            for other, cents in edges:
                lines.append(f"{name} -> {other}: {fmt(cents)}")
        return "\n".join(lines)

    def _require(self, name):
        """Raise KeyError if name is not a node. O(1)."""
        if name not in self.adj:
            raise KeyError(f"unknown person: {name}")


def build_raw_graph(expenses):
    """Build the 'before' graph from RoomSplit.expenses, a list of (payer, shares).

    For each share of someone other than the payer that is above 0, adds an
    edge person -> payer. O(total shares).
    """
    graph = DebtGraph()
    for payer, shares in expenses:
        for person, share in shares.items():
            if person != payer and share > 0:
                graph.add_edge(person, payer, share)
    return graph


def build_simplified_graph(payments):
    """Build the 'after' graph from RoomSplit.simplify() output. O(P) for P payments."""
    graph = DebtGraph()
    for debtor, creditor, cents in payments:
        graph.add_edge(debtor, creditor, cents)
    return graph
