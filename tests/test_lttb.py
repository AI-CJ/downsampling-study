import unittest

from sampling import lttb_indices
from spike_demo import measure_spike


class LTTBTests(unittest.TestCase):
    def test_time_spacing_changes_the_selected_point(self):
        values = [0, 1, 2, 3]
        self.assertEqual(lttb_indices(range(4), values, 3), [0, 1, 3])
        times = [0, 3, 4, 12]
        self.assertEqual(lttb_indices(times, values, 3), [0, 2, 3])
        offset = 10**18
        self.assertEqual(lttb_indices([offset + t for t in times], values, 3), [0, 2, 3])

    def test_flat_buckets_keep_first_even_with_remainder(self):
        self.assertEqual(lttb_indices(range(10), [2] * 10, 5), [0, 1, 4, 7, 9])

    def test_small_budgets_and_inputs(self):
        for n in range(12):
            times = range(n)
            for budget in range(14):
                indices = lttb_indices(times, times, budget)
                self.assertEqual(len(indices), min(budget, n))
                self.assertEqual(indices, sorted(set(indices)))
                if indices:
                    self.assertEqual(indices[0], 0)
                if len(indices) >= 2:
                    self.assertEqual(indices[-1], n - 1)

    def test_invalid_coordinates_and_budget(self):
        for times, values, budget in [
            ([0], [], 1), ([1, 1], [0, 1], 1), ([1, 0], [0, 0], 2),
            ([float("inf")], [0], 1), ([0], [float("nan")], 1), ([], [], -1),
            ([], [], True),
        ]:
            with self.subTest(times=times, values=values, budget=budget):
                with self.assertRaises(ValueError):
                    lttb_indices(times, values, budget)

    def test_single_spike(self):
        result = measure_spike(10, 51, "lttb")
        self.assertEqual(len(result["indices"]), 10)
        self.assertIn(51, result["indices"])
        self.assertEqual(result["sampled_peak"], 10)
