"""Select original observations under a point budget."""

from collections.abc import Sequence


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
