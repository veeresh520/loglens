import re
from collections import Counter
from datetime import timedelta

from loglens.parser import TIME_FORMAT


def count_by_level(entries):
    """Return a Counter of how many entries each log level has."""
    return Counter(entry.level for entry in entries)


def count_errors(entries):
    """Count ERROR and CRITICAL entries."""
    return sum(1 for entry in entries if entry.is_error)


def count_warnings(entries):
    """Count WARNING entries."""
    return sum(1 for entry in entries if entry.is_warning)


def filter_by_level(entries, level):
    """Return only the entries with the given level."""
    return [entry for entry in entries if entry.level == level.upper()]


def normalize_message(message):
    """Replace numbers so similar messages group together."""
    return re.sub(r"\d+", "<n>", message)


def top_messages(entries, n=5):
    """Return the n most common error messages as (message, count) pairs."""
    counter = Counter(normalize_message(e.message) for e in entries if e.is_error)
    return counter.most_common(n)


def find_repeated_failures(entries, threshold=3):
    """Return error messages that happen at least `threshold` times."""
    counter = Counter(normalize_message(e.message) for e in entries if e.is_error)
    return {msg: count for msg, count in counter.items() if count >= threshold}


def errors_per_hour(entries):
    """Return a dict like {"2026-12-01 09:00": 5} of errors per hour."""
    hours = Counter(
        e.timestamp.strftime("%Y-%m-%d %H:00") for e in entries if e.is_error
    )
    return dict(hours)


def busiest_hour(entries):
    """Return the hour with the most errors, or None if there are none."""
    per_hour = errors_per_hour(entries)
    if not per_hour:
        return None
    return max(per_hour, key=per_hour.get)


def time_range(entries):
    """Return (first, last) timestamps, or None for an empty log."""
    stamps = [entry.timestamp for entry in entries]
    if not stamps:
        return None
    return min(stamps), max(stamps)
