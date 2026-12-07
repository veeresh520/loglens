"""Analysis helpers: count, group and detect problems in log entries."""

import re
from collections import Counter
from datetime import timedelta

from loglens.parser import TIME_FORMAT, level_rank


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


def find_error_bursts(entries, window_minutes=5, threshold=5):
    """Return start times where `threshold` or more errors hit inside one window."""
    errors = sorted((e for e in entries if e.is_error), key=lambda e: e.timestamp)
    window = timedelta(minutes=window_minutes)
    bursts = set()
    start = 0
    for end in range(len(errors)):
        while errors[end].timestamp - errors[start].timestamp > window:
            start += 1
        if end - start + 1 >= threshold:
            bursts.add(errors[start].timestamp)
    return sorted(bursts)


def error_rate(entries):
    """Return the percentage of entries that are errors."""
    entries = list(entries)
    if not entries:
        return 0.0
    return round(count_errors(entries) / len(entries) * 100, 2)


def summarize(entries, threshold=3, top=5):
    """Build one summary dict that the reports are made from."""
    entries = list(entries)
    first_seen, last_seen = format_time_range(entries)
    return {
        "total": len(entries),
        "first_seen": first_seen,
        "last_seen": last_seen,
        "levels": dict(count_by_level(entries)),
        "errors": count_errors(entries),
        "unique_errors": unique_error_count(entries),
        "warnings": count_warnings(entries),
        "error_rate": error_rate(entries),
        "top_errors": top_messages(entries, top),
        "repeated_failures": find_repeated_failures(entries, threshold),
        "busiest_hour": busiest_hour(entries),
        "bursts": [t.strftime(TIME_FORMAT) for t in find_error_bursts(entries)],
    }


def unique_error_count(entries):
    """Count how many different error messages exist (numbers ignored)."""
    return len({normalize_message(e.message) for e in entries if e.is_error})


def filter_by_date_range(entries, since=None, until=None):
    """Keep entries between `since` and `until` (either one can be None)."""
    return [
        e for e in entries
        if (since is None or e.timestamp >= since)
        and (until is None or e.timestamp <= until)
    ]


def filter_min_level(entries, level):
    """Keep entries at `level` or more severe."""
    minimum = level_rank(level)
    return [e for e in entries if level_rank(e.level) >= minimum]


def format_time_range(entries):
    """Return (first, last) timestamps as text, or (None, None) when empty."""
    span = time_range(entries)
    if span is None:
        return None, None
    return span[0].strftime(TIME_FORMAT), span[1].strftime(TIME_FORMAT)
