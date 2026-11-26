"""Compare equal-width interior buckets with tsdownsample 0.1.4.1."""
import numpy as np
from tsdownsample import MinMaxDownsampler

from sampling import minmax_indices


def main():
    rng = np.random.default_rng(36)
    reference = MinMaxDownsampler()
    count = 0
    for buckets in (1, 2, 4, 8):
        for width in (3, 5, 12):
            for _ in range(10):
                values = rng.permutation(buckets * width + 2).astype(float)
                interior = reference.downsample(values[1:-1], n_out=2 * buckets)
                expected = [0, *(interior + 1), len(values) - 1]
                if minmax_indices(values, 2 * buckets + 2) != expected:
                    raise AssertionError(f"mismatch on case {count + 1}, {buckets=}, {width=}")
                count += 1
    print(f"{count} reference cases matched")


if __name__ == "__main__":
    main()
