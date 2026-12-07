"""Log line parsing for LogLens."""
import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, Iterator, Optional

LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")

TIME_FORMAT = "%Y-%m-%d %H:%M:%S"

LOG_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+"
    r"(?P<level>DEBUG|INFO|WARNING|ERROR|CRITICAL)\s+"
    r"(?P<message>.*)$"
)


@dataclass
class LogEntry:
    timestamp: datetime
    level: str
    message: str

    @property
    def is_error(self) -> bool:
        return self.level in ("ERROR", "CRITICAL")

    @property
    def is_warning(self) -> bool:
        return self.level == "WARNING"


def parse_line(line: str) -> Optional[LogEntry]:
    """Turn one log line into a LogEntry, or None if it is not a log line."""
    match = LOG_PATTERN.match(line.strip())
    if not match:
        return None
    return LogEntry(
        timestamp=datetime.strptime(match.group("timestamp"), TIME_FORMAT),
        level=match.group("level"),
        message=match.group("message").strip(),
    )


def parse_lines(lines: Iterable[str]) -> Iterator[LogEntry]:
    """Yield a LogEntry for every valid line and skip the rest."""
    for line in lines:
        entry = parse_line(line)
        if entry:
            yield entry


def read_log_file(path: str, fmt: str = "text") -> Iterator[LogEntry]:
    """Read a log file from disk and yield its entries.

    fmt can be "text", "json" or "auto" (guess for every line).
    """
    with open(path, encoding="utf-8") as f:
        yield from PARSERS[fmt](f)


def is_valid_level(level: str) -> bool:
    """Check if a string is a known log level."""
    return level.upper() in LEVELS


def parse_date_arg(value: str, end_of_day: bool = False) -> datetime:
    """Parse "YYYY-MM-DD" or "YYYY-MM-DD HH:MM[:SS]" into a datetime.

    With end_of_day=True, a date without a time means the end of that day.
    """
    text = value.strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass
    try:
        day = datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        raise ValueError(f"invalid date: {value!r} (use YYYY-MM-DD or YYYY-MM-DD HH:MM:SS)")
    return day.replace(hour=23, minute=59, second=59) if end_of_day else day


def read_stdin(fmt: str = "text") -> Iterator[LogEntry]:
    """Read log entries piped into the program."""
    yield from PARSERS[fmt](sys.stdin)


def level_rank(level: str) -> int:
    """Return how severe a level is (DEBUG=0 up to CRITICAL=4)."""
    return LEVELS.index(level.upper())


LEVEL_ALIASES = {"WARN": "WARNING", "ERR": "ERROR", "FATAL": "CRITICAL"}


def normalize_level(level) -> str:
    """Upper-case a level and map common aliases (WARN, FATAL...) to ours."""
    text = str(level).strip().upper()
    return LEVEL_ALIASES.get(text, text)


def parse_json_timestamp(value) -> datetime:
    """Read a timestamp like 2026-12-02T08:10:22 (a trailing Z is ignored)."""
    text = str(value).strip()
    if text.endswith("Z"):
        text = text[:-1]
    return datetime.fromisoformat(text)


def parse_json_line(line: str) -> Optional[LogEntry]:
    """Turn one JSON log line into a LogEntry, or None if it is not valid."""
    try:
        data = json.loads(line)
        if not isinstance(data, dict):
            return None
        level = normalize_level(data["level"])
        if level not in LEVELS:
            return None
        return LogEntry(
            timestamp=parse_json_timestamp(data["timestamp"]),
            level=level,
            message=str(data["message"]).strip(),
        )
    except (ValueError, KeyError, TypeError):
        return None


def detect_format(line: str) -> str:
    """Guess if a line is a JSON log line or a plain text log line."""
    return "json" if line.lstrip().startswith("{") else "text"


def parse_any_line(line: str) -> Optional[LogEntry]:
    """Parse a line as JSON or text, whichever it looks like."""
    if detect_format(line) == "json":
        return parse_json_line(line)
    return parse_line(line)


def parse_any_lines(lines: Iterable[str]) -> Iterator[LogEntry]:
    """Yield entries from lines that mix JSON and text formats."""
    for line in lines:
        entry = parse_any_line(line)
        if entry:
            yield entry


def parse_json_lines(lines: Iterable[str]) -> Iterator[LogEntry]:
    """Yield an entry for every valid JSON log line."""
    for line in lines:
        entry = parse_json_line(line)
        if entry:
            yield entry


PARSERS = {"text": parse_lines, "json": parse_json_lines, "auto": parse_any_lines}
