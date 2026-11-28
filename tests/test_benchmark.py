import statistics
import unittest

from benchmark import fixed_signal, measure


class BenchmarkTests(unittest.TestCase):
    def test_repeated_signal_preserves_order_and_spikes(self):
        times, values = fixed_signal(202)
        self.assertEqual(len(times), 202)
        self.assertTrue(all(a < b for a, b in zip(times, times[1:])))
        self.assertEqual(values[:101], values[101:])
        self.assertEqual(values.index(max(values)), 51)
        self.assertEqual(fixed_signal(20), (times[:20], values[:20]))

    def test_measure_reports_actual_count_and_median(self):
        times, values = fixed_signal(101)
        row = measure("minmax", times, values, budget=11, trials=3)
        self.assertEqual(row["selected"], 10)
        self.assertEqual(len(row["durations_ns"]), 3)
        self.assertEqual(row["median_ns"], statistics.median(row["durations_ns"]))
        self.assertGreater(row["peak_python_bytes"], 0)
