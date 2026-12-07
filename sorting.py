"""Hand-written merge sort for RoomSplit. No built-in sorted() / list.sort() here."""


def _identity(x):
    """Default key: sort by the item itself. O(1)."""
    return x


def merge(left, right, key, reverse):
    """Combine two already-sorted lists into one sorted list. O(n).

    Ascending: take from left when key(left_item) <= key(right_item).
    Descending: take from left when key(left_item) >= key(right_item).
    Taking from left on ties keeps equal items in their original order (stable).
    """
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        a, b = key(left[i]), key(right[j])
        take_left = a >= b if reverse else a <= b
        if take_left:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def merge_sort(items, key=None, reverse=False):
    """Return a NEW sorted list; the original is not changed.

    key: function giving what to sort by (default: the item itself).
    reverse=True sorts biggest to smallest. Stable in both directions.
    How it works: split in half, sort each half recursively, merge the halves.
    Time O(n log n), extra space O(n).
    """
    if key is None:
        key = _identity
    items = list(items)
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    left = merge_sort(items[:mid], key, reverse)
    right = merge_sort(items[mid:], key, reverse)
    return merge(left, right, key, reverse)
