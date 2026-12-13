"""Sums up what was measured over a period. Pure: no network."""

PERCENT = {"cpu": "processorProcent", "memory": "geheugenProcent", "storage": "opslagProcent"}
SPEEDS = {"download_bits_per_second": "downloadMbit", "upload_bits_per_second": "uploadMbit"}
SECONDS_PER_DAY = 86400
BITS_PER_MBIT = 1_000_000
# Less than this says nothing about how fast something grows.
MIN_DAYS = 3
MIN_GROWTH_PER_DAY = 0.0005


def _summary(values: list[float], factor: float) -> dict:
    return {
        "nu": round(values[-1] * factor, 1),
        "gemiddeld": round(sum(values) / len(values) * factor, 1),
        "hoogste": round(max(values) * factor, 1),
    }


def figures(points: list) -> dict:
    """Per figure the latest, average and highest. What was not measured is left out."""
    result = {}
    for field, label, factor in [*((f, l, 100) for f, l in PERCENT.items()),
                                 *((f, l, 1 / BITS_PER_MBIT) for f, l in SPEEDS.items())]:
        values = [value for point in points if (value := getattr(point, field, None)) is not None]
        if values:
            result[label] = _summary(values, factor)
    return result


def storage_forecast(points: list) -> str | None:
    """When the storage is full if it keeps growing as it did. None when that cannot be told."""
    measured = [point for point in points if point.storage]
    if not measured:
        return None
    days = (measured[-1].time - measured[0].time) / SECONDS_PER_DAY
    if days < MIN_DAYS:
        return None
    growth = (measured[-1].storage - measured[0].storage) / days
    if growth < MIN_GROWTH_PER_DAY:
        return "De opslag groeit in deze periode niet of nauwelijks."
    left = round((1 - measured[-1].storage) / growth)
    return f"Ruwe schatting: groeit de opslag zo door, dan is hij over {left} dagen vol."
