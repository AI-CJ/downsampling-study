import unittest

from sampling import minmax_indices, uniform_indices
from spike_demo import measure_spike


class MinMaxTests(unittest.TestCase):
    def test_extrema_stay_in_time_order(self):
        values = [0, 8, -6, 3, 2, 3, -4, 9, 0]
        self.assertEqual(minmax_indices(values, 6), [0, 1, 2, 6, 7, 8])

    def test_ties_and_flat_buckets(self):
        self.assertEqual(minmax_indices([0, 3, -1, -1, 3, 0], 4), [0, 2, 4, 5])
        self.assertEqual(minmax_indices([1] * 12, 7), [0, 1, 5, 6, 10, 11])

    def test_small_inputs_and_budgets(self):
        for n in range(10):
            for budget in range(12):
                values = list(range(n))
                indices = minmax_indices(values, budget)
                if budget < 4 or budget >= n:
                    self.assertEqual(indices, uniform_indices(n, budget))
                else:
                    self.assertEqual(len(indices), budget - budget % 2)
                    self.assertEqual(indices, sorted(set(indices)))
                    self.assertEqual((indices[0], indices[-1]), (0, n - 1))

    def test_invalid_budget(self):
        for budget in [-1, 3.5, True]:
            with self.assertRaises(ValueError):
                minmax_indices([], budget)

    def test_peak_with_equal_output_counts(self):
        uniform = measure_spike(10, 51)
        minmax = measure_spike(10, 51, "minmax")
        self.assertEqual(len(uniform["indices"]), len(minmax["indices"]))
        self.assertEqual(uniform["sampled_peak"], 0)
        self.assertEqual(minmax["sampled_peak"], 10)
        self.assertTrue(minmax["event_retained"])
