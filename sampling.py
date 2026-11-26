"""Select observations at approximately equal index intervals."""


def uniform_indices(length: int, budget: int) -> list[int]:
    """Return up to budget indices in order, including both ends when possible."""
    for name, value in (("length", length), ("budget", budget)):
        if type(value) is not int or value < 0:
            raise ValueError(f"{name} must be a nonnegative integer")

    count = min(length, budget)
    if count < 2:
        return list(range(count))
    return [i * (length - 1) // (count - 1) for i in range(count)]
