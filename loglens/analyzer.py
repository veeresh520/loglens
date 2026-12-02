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
