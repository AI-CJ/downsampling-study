"""Compare selected observations with lttb 0.3.2 on seeded signals."""
import lttb
import numpy as np

from sampling import lttb_indices


def main():
    rng = np.random.default_rng(2026)
    count = 0
    for length in (7, 24, 101, 250):
        for _ in range(10):
            times = rng.integers(1, 25, size=length).cumsum()
            values = rng.normal(size=length)
            points = np.column_stack((times, values))
            for budget in (3, 4, 6, length - 1):
                indices = lttb_indices(times.tolist(), values.tolist(), budget)
                expected = lttb.downsample(points, n_out=budget)
                np.testing.assert_array_equal(points[indices], expected)
                count += 1
    print(f"{count} reference comparisons matched")


if __name__ == "__main__":
    main()
