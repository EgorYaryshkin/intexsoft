from typing import Dict, List, Tuple


def add_reading(readings: Dict[str, int], month: str, value: int) -> None:
    if value < 0:
        raise ValueError("value must be >= 0")
    if readings:
        last_month = max(readings.keys())
        if month < last_month:
            raise ValueError("month out of order")
        if value < readings[last_month]:
            raise ValueError("new reading must be >= previous")
    readings[month] = value


def monthly_usage(readings: Dict[str, int]) -> Dict[str, int]:
    months = sorted(readings.keys())
    usage: Dict[str, int] = {}
    for i in range(1, len(months)):
        prev, cur = months[i - 1], months[i]
        usage[cur] = readings[cur] - readings[prev]
    return usage


def average_usage(readings: Dict[str, int]) -> float:
    usage = monthly_usage(readings)
    if not usage:
        raise ValueError("need at least 2 readings")
    return sum(usage.values()) / len(usage)


def max_usage_month(readings: Dict[str, int]) -> Tuple[str, int]:
    usage = monthly_usage(readings)
    if not usage:
        raise ValueError("need at least 2 readings")
    return max(usage.items(), key=lambda x: x[1])
