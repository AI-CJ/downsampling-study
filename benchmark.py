"""Measure the three Python samplers on fixed-size inputs."""
import json
import platform
import statistics
import time
import tracemalloc

from gap_study import example_recording
from sampling import sample_indices


def fixed_signal(size):
    segment = example_recording()[0]
    period = segment.times[-1] + 2
    times, values = [], []
    for i in range(size):
        cycle, row = divmod(i, len(segment.times))
        times.append(cycle * period + segment.times[row])
        values.append(segment.values[row])
    return times, values


def measure(method, times, values, budget, trials=9):
    sample_indices(method, times, values, budget)
    durations = []
    for _ in range(trials):
        start = time.perf_counter_ns()
        indices = sample_indices(method, times, values, budget)
        durations.append(time.perf_counter_ns() - start)
        del indices

    tracemalloc.start()
    try:
        indices = sample_indices(method, times, values, budget)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return dict(method=method, rows=len(times), budget=budget, selected=len(indices),
                durations_ns=durations, median_ns=statistics.median(durations),
                peak_python_bytes=peak)


if __name__ == "__main__":
    results = []
    for size in (10_000, 100_000):
        times, values = fixed_signal(size)
        for method in ("uniform", "minmax", "lttb"):
            results.append(measure(method, times, values, budget=200))
    print(json.dumps(dict(python=platform.python_version(), system=platform.system(),
                          architecture=platform.machine(), results=results), indent=2))
