import unittest

from gap_study import Segment, evaluate, example_recording, squared_error


class GapStudyTests(unittest.TestCase):
    def test_interpolation_uses_elapsed_time(self):
        segment = Segment([0, 1, 4], [0, 3, 8], (1,))
        self.assertEqual(squared_error(segment, [0, 2]), 1)
        self.assertAlmostEqual(evaluate([segment], "uniform", 2)["rmse"], (1 / 3) ** 0.5)

    def test_gap_width_does_not_change_error(self):
        before = Segment([0, 1, 2], [0, 6, 0], (1,))
        for start in (3, 30000):
            after = Segment([start, start + 2, start + 4], [50, 50, 50], ())
            row = evaluate([before, after], "uniform", 2)
            self.assertEqual(row["selected"], 4)
            self.assertEqual(row["observations"], 6)
            self.assertAlmostEqual(row["rmse"], 6 ** 0.5)
            self.assertEqual(row["events_retained"], 0)

    def test_full_resolution_recovers_both_events(self):
        for method in ("uniform", "minmax", "lttb"):
            row = evaluate(example_recording(), method, 101)
            self.assertEqual(row["rmse"], 0)
            self.assertEqual(row["events_retained"], 2)
            self.assertEqual(row["observations"], 202)

    def test_empty_and_too_small_budget(self):
        self.assertIsNone(evaluate([], "uniform", 10)["rmse"])
        with self.assertRaises(ValueError):
            evaluate(example_recording(), "uniform", 1)

    def test_ten_slots_per_segment(self):
        for method, expected in [("uniform", 0), ("minmax", 2), ("lttb", 2)]:
            row = evaluate(example_recording(), method, 10)
            self.assertEqual(row["events_retained"], expected)
            self.assertEqual(row["selected"], 20)
