"""Compare reconstruction error and event retention across two recording segments."""
import argparse
import csv
from dataclasses import dataclass
from math import sqrt
import sys

from sampling import sample_indices


@dataclass
class Segment:
    times: list[int]
    values: list[float]
    events: tuple[int, ...]


def example_recording() -> list[Segment]:
    segments = []
    for start, baseline, event, amplitude in [(0, 0, 51, 10), (500, 8, 73, -12)]:
        times = [start]
        for i in range(100):
            times.append(times[-1] + (1, 3, 2)[i % 3])
        # A flat baseline followed by a gradual rise and another flat region.
        values = [baseline + min(max(t - start - 40, 0), 100) / 25 for t in times]
        values[event] += amplitude
        segments.append(Segment(times, values, (event,)))
    return segments


def squared_error(segment: Segment, indices: list[int]) -> float:
    """Sum squared residuals at omitted observations within one segment."""
    times, values = segment.times, segment.values
    total = 0.0
    for left, right in zip(indices, indices[1:]):
        for i in range(left + 1, right):
            fraction = (times[i] - times[left]) / (times[right] - times[left])
            estimate = values[left] + fraction * (values[right] - values[left])
            total += (values[i] - estimate) ** 2
    return total


def evaluate(segments: list[Segment], method: str, budget: int) -> dict:
    if budget < 2:
        raise ValueError("each segment needs at least two slots for its endpoints")
    error = 0.0
    kept = retained = observations = events = 0
    for segment in segments:
        indices = sample_indices(method, segment.times, segment.values, budget)
        error += squared_error(segment, indices)
        kept += len(indices)
        retained += sum(i in indices for i in segment.events)
        observations += len(segment.values)
        events += len(segment.events)
    return dict(method=method, selected=kept, observations=observations,
                events_retained=retained, events_total=events,
                rmse=sqrt(error / observations) if observations else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--per-segment", type=int, default=10)
    args = parser.parse_args()
    if args.per_segment < 2:
        parser.error("--per-segment must be at least 2")
    recording = example_recording()
    rows = [evaluate(recording, method, args.per_segment) for method in ("uniform", "minmax", "lttb")]
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
