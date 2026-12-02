import re
from collections import Counter
from datetime import timedelta

from loglens.parser import TIME_FORMAT


def count_by_level(entries):
    """Return a Counter of how many entries each log level has."""
    return Counter(entry.level for entry in entries)
