"""Select original observations under a point budget."""

from collections.abc import Sequence
from math import isfinite


def uniform_indices(length: int, budget: int) -> list[int]:
    """Return up to budget indices in order, including both ends when possible."""
    for name, value in (("length", length), ("budget", budget)):
        if type(value) is not int or value < 0:
            raise ValueError(f"{name} must be a nonnegative integer")

    count = min(length, budget)
    if count < 2:
        return list(range(count))
    return [i * (length - 1) // (count - 1) for i in range(count)]


def minmax_indices(values: Sequence[float], budget: int) -> list[int]:
    """Keep endpoints and the low and high observations in each interior bucket."""
    if type(budget) is not int or budget < 0:
        raise ValueError("budget must be a nonnegative integer")
    length = len(values)
    if budget < 4 or budget >= length:
        return uniform_indices(length, budget)

    buckets = (budget - 2) // 2
    selected = [0]
    for bucket in range(buckets):
        start = 1 + bucket * (length - 2) // buckets
        stop = 1 + (bucket + 1) * (length - 2) // buckets
        low = high = start
        for i in range(start + 1, stop):
            if values[i] < values[low]:
                low = i
            if values[i] >= values[high]:
                high = i
        selected.extend(sorted((low, high)))
    selected.append(length - 1)
    return selected


def lttb_indices(times: Sequence[float], values: Sequence[float], budget: int) -> list[int]:
    """Choose one point per interior bucket using triangle area in time/value space."""
    length = len(times)
    if length != len(values):
        raise ValueError("times and values must have the same length")
    if type(budget) is not int or budget < 0:
        raise ValueError("budget must be a nonnegative integer")
    for i, (time, value) in enumerate(zip(times, values)):
        if not isfinite(time) or not isfinite(value):
            raise ValueError("times and values must be finite")
        if i and time <= times[i - 1]:
            raise ValueError("times must be strictly increasing")
    if budget < 3 or budget >= length:
        return uniform_indices(length, budget)

    buckets = budget - 2
    width, extra = divmod(length - 2, buckets)
    start = 1
    selected = [0]
    for bucket in range(buckets):
        stop = start + width + (bucket < extra)
        next_stop = min(length, stop + width + (bucket + 1 < extra))
        anchor = selected[-1]
        # Center before averaging to preserve small differences in large timestamps.
        dx = sum(times[j] - times[anchor] for j in range(stop, next_stop)) / (next_stop - stop)
        dy = sum(values[j] - values[anchor] for j in range(stop, next_stop)) / (next_stop - stop)
        best = start
        largest = -1.0
        for i in range(start, stop):
            area = abs((times[i] - times[anchor]) * dy - (values[i] - values[anchor]) * dx)
            if area > largest:
                best, largest = i, area
        selected.append(best)
        start = stop
    selected.append(length - 1)
    return selected


def sample_indices(method: str, times: Sequence[float], values: Sequence[float], budget: int) -> list[int]:
    if len(times) != len(values):
        raise ValueError("times and values must have the same length")
    if method == "uniform":
        return uniform_indices(len(values), budget)
    elif method == "minmax":
        return minmax_indices(values, budget)
    elif method == "lttb":
        return lttb_indices(times, values, budget)
    else:
        raise ValueError(f"unknown method: {method}")
