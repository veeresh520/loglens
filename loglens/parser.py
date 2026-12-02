"""Log line parsing for LogLens."""
import re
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
