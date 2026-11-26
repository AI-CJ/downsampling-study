import unittest

from sampling import uniform_indices
from spike_demo import measure_spike


class UniformTests(unittest.TestCase):
    def test_small_inputs_and_budgets(self):
        for length, budget, expected in [
            (0, 5, []), (5, 0, []), (5, 1, [0]), (1, 1, [0]),
            (5, 2, [0, 4]), (3, 8, [0, 1, 2]),
        ]:
            with self.subTest(length=length, budget=budget):
                self.assertEqual(uniform_indices(length, budget), expected)

    def test_fractional_positions_round_down(self):
        self.assertEqual(uniform_indices(9, 4), [0, 2, 5, 8])

    def test_budget_order_endpoints_and_spacing(self):
        for length in range(2, 40):
            for budget in range(2, length + 1):
                indices = uniform_indices(length, budget)
                self.assertEqual(len(indices), budget)
                self.assertEqual(indices[0], 0)
                self.assertEqual(indices[-1], length - 1)
                steps = [b - a for a, b in zip(indices, indices[1:])]
                self.assertGreater(min(steps), 0)
                self.assertLessEqual(max(steps) - min(steps), 1)

    def test_invalid_arguments(self):
        for bad in [-1, 2.5, True]:
            with self.assertRaises(ValueError):
                uniform_indices(10, bad)
            with self.assertRaises(ValueError):
                uniform_indices(bad, 10)

    def test_moving_peak_by_one_changes_retention(self):
        missed = measure_spike(11, 51)
        kept = measure_spike(11, 50)
        self.assertEqual(missed["indices"], kept["indices"])
        self.assertEqual(missed["original_peak"], 10)
        self.assertEqual(missed["sampled_peak"], 0)
        self.assertFalse(missed["event_retained"])
        self.assertEqual(kept["sampled_peak"], 10)
        self.assertTrue(kept["event_retained"])

    def test_no_samples_have_no_peak(self):
        self.assertIsNone(measure_spike(0, 51)["sampled_peak"])


if __name__ == "__main__":
    unittest.main()
