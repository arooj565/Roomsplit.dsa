import random
import unittest
from sorting import merge_sort, merge


class TestMergeSort(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(merge_sort([5, 2, 9, 1]), [1, 2, 5, 9])

    def test_empty_and_single(self):
        self.assertEqual(merge_sort([]), [])
        self.assertEqual(merge_sort([7]), [7])

    def test_matches_python_sorted_both_directions(self):
        for _ in range(200):
            data = [random.randint(-50, 50) for _ in range(random.randint(0, 60))]
            self.assertEqual(merge_sort(data), sorted(data))
            self.assertEqual(merge_sort(data, reverse=True), sorted(data, reverse=True))

    def test_key_function(self):
        names = ['Sara', 'Ali', 'omar']
        self.assertEqual(merge_sort(names, key=lambda s: s.lower()), ['Ali', 'omar', 'Sara'])

    def test_balances_biggest_first(self):
        pairs = [('Ali', 4500), ('Sara', 0), ('Omar', -4500)]
        self.assertEqual(merge_sort(pairs, key=lambda p: p[1], reverse=True),
                         [('Ali', 4500), ('Sara', 0), ('Omar', -4500)])
        self.assertEqual(merge_sort(pairs, key=lambda p: p[1]),
                         [('Omar', -4500), ('Sara', 0), ('Ali', 4500)])

    def test_stable_when_keys_equal(self):
        data = [(1, 'a'), (0, 'b'), (1, 'c'), (0, 'd'), (1, 'e')]
        self.assertEqual(merge_sort(data, key=lambda p: p[0]),
                         [(0, 'b'), (0, 'd'), (1, 'a'), (1, 'c'), (1, 'e')])
        self.assertEqual(merge_sort(data, key=lambda p: p[0], reverse=True),
                         [(1, 'a'), (1, 'c'), (1, 'e'), (0, 'b'), (0, 'd')])

    def test_stability_random_matches_python(self):
        for _ in range(100):
            data = [(random.randint(0, 5), i) for i in range(random.randint(0, 40))]
            self.assertEqual(merge_sort(data, key=lambda p: p[0]),
                             sorted(data, key=lambda p: p[0]))
            self.assertEqual(merge_sort(data, key=lambda p: p[0], reverse=True),
                             sorted(data, key=lambda p: p[0], reverse=True))

    def test_original_not_changed(self):
        data = [3, 1, 2]
        merge_sort(data)
        self.assertEqual(data, [3, 1, 2])

    def test_merge_helper(self):
        self.assertEqual(merge([1, 4, 9], [2, 3, 10], lambda x: x, False), [1, 2, 3, 4, 9, 10])


if __name__ == '__main__':
    unittest.main()
