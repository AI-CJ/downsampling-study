"""Measure whether uniform sampling keeps a one-observation peak."""
import argparse

from sampling import uniform_indices


def measure_spike(budget: int, spike_index: int) -> dict:
    length = 101
    if not 0 <= spike_index < length:
        raise ValueError("spike index must be between 0 and 100")
    signal = [0] * length
    signal[spike_index] = 10
    indices = uniform_indices(length, budget)
    return {
        "indices": indices,
        "original_peak": max(signal),
        "sampled_peak": max((signal[i] for i in indices), default=None),
        "event_retained": spike_index in indices,
    }


if __name__ == "__main__":
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--budget", type=int, default=11)
    parser.add_argument("--spike-index", type=int, default=51)
    args = parser.parse_args()
    try:
        result = measure_spike(args.budget, args.spike_index)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
