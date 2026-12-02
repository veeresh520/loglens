"""Log line parsing for LogLens."""
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, Iterator, Optional

LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
