# LogLens Commit Plan (73 commits)

Open this file in VS Code and go top to bottom. Every step is **one commit**: make the change, save, commit with the given message. Tick the box when done.

## Before you start

```bash
git clone https://github.com/veereshr4446/loglens.git
cd loglens
code .
python -m venv .venv
.venv\Scripts\activate        # Windows (use: source .venv/bin/activate on Mac/Linux)
git config user.email           # must be the email linked to your GitHub account, or commits won't count
```

## How to commit each step

```bash
git add <the file you just changed>
git commit -m "<message from the step>"
git push                        # push every 5-10 commits, not after each one
```

## Rules for this file

- **New file** means create it with exactly that content.
- **Add to the bottom** means paste at the end of the file.
- **Find / Replace** means search for the exact text in the file and swap it.
- **Paste above the `return`** means put the code inside that function, right above its `return` line.
- Best moments to try it: after step 50 run `python -m loglens samples/app.log`, and after step 63 run `python -m pytest`.
- Never change the file order. Each step builds on the one before it.

---

## Phase 1: Setup

### 01. `chore: add gitignore`
New file `.gitignore`:

````text
__pycache__/
*.pyc
.venv/
venv/
.pytest_cache/
.vscode/
*.egg-info/
dist/
build/
````

- [ ] done

### 02. `docs: add MIT license`
New file `LICENSE`:

````text
MIT License

Copyright (c) 2026 Viresh Ranjanagi

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
````

- [ ] done

### 03. `chore: add requirements.txt`
New file `requirements.txt`:

````text
pytest>=7.0
````

- [ ] done

### 04. `docs: add project title and description to readme`
Replace everything in `README.md` with:

````markdown
# LogLens

Smart log analyzer: find errors, count warnings, detect repeated failures and generate reports.

> Work in progress.
````

- [ ] done

### 05. `chore: add loglens package`
New file `loglens/__init__.py`:

````python
"""LogLens - smart log analyzer."""

__version__ = "0.1.0"
````

- [ ] done

### 06. `build: add pyproject.toml`
New file `pyproject.toml`:

````toml
[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[project]
name = "loglens"
version = "0.1.0"
description = "Smart log analyzer: find errors, count warnings, detect repeated failures"
readme = "README.md"
requires-python = ">=3.8"
license = {text = "MIT"}

[project.scripts]
loglens = "loglens.cli:main"

[tool.setuptools]
packages = ["loglens"]
````

- [ ] done

## Phase 2: Parser

### 07. `feat(parser): add parser module and log levels`
New file `loglens/parser.py`:

````python
"""Log line parsing for LogLens."""
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, Iterator, Optional

LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
````

- [ ] done

### 08. `feat(parser): add timestamp format and log line regex`
Add to the bottom of `loglens/parser.py`:

````python

TIME_FORMAT = "%Y-%m-%d %H:%M:%S"

LOG_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+"
    r"(?P<level>DEBUG|INFO|WARNING|ERROR|CRITICAL)\s+"
    r"(?P<message>.*)$"
)
````

- [ ] done

### 09. `feat(parser): add LogEntry dataclass`
Add to the bottom of `loglens/parser.py`:

````python


@dataclass
class LogEntry:
    timestamp: datetime
    level: str
    message: str
````

- [ ] done

### 10. `feat(parser): add parse_line`
Add to the bottom of `loglens/parser.py`:

````python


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
````

- [ ] done

### 11. `feat(parser): add parse_lines generator`
Add to the bottom of `loglens/parser.py`:

````python


def parse_lines(lines: Iterable[str]) -> Iterator[LogEntry]:
    """Yield a LogEntry for every valid line and skip the rest."""
    for line in lines:
        entry = parse_line(line)
        if entry:
            yield entry
````

- [ ] done

### 12. `feat(parser): add read_log_file`
Add to the bottom of `loglens/parser.py`:

````python


def read_log_file(path: str) -> Iterator[LogEntry]:
    """Read a log file from disk and yield its entries."""
    with open(path, encoding="utf-8") as f:
        yield from parse_lines(f)
````

- [ ] done

### 13. `feat(parser): add is_valid_level helper`
Add to the bottom of `loglens/parser.py`:

````python


def is_valid_level(level: str) -> bool:
    """Check if a string is a known log level."""
    return level.upper() in LEVELS
````

- [ ] done

### 14. `feat(parser): add is_error and is_warning properties`
In `loglens/parser.py`, find:

````python
    message: str
````

Replace with:

````python
    message: str

    @property
    def is_error(self) -> bool:
        return self.level in ("ERROR", "CRITICAL")

    @property
    def is_warning(self) -> bool:
        return self.level == "WARNING"
````

- [ ] done

## Phase 3: Analysis

### 15. `feat(analyzer): add count_by_level`
New file `loglens/analyzer.py`:

````python
import re
from collections import Counter
from datetime import timedelta

from loglens.parser import TIME_FORMAT


def count_by_level(entries):
    """Return a Counter of how many entries each log level has."""
    return Counter(entry.level for entry in entries)
````

- [ ] done

### 16. `feat(analyzer): add count_errors`
Add to the bottom of `loglens/analyzer.py`:

````python


def count_errors(entries):
    """Count ERROR and CRITICAL entries."""
    return sum(1 for entry in entries if entry.is_error)
````

- [ ] done

### 17. `feat(analyzer): add count_warnings`
Add to the bottom of `loglens/analyzer.py`:

````python


def count_warnings(entries):
    """Count WARNING entries."""
    return sum(1 for entry in entries if entry.is_warning)
````

- [ ] done

### 18. `feat(analyzer): add filter_by_level`
Add to the bottom of `loglens/analyzer.py`:

````python


def filter_by_level(entries, level):
    """Return only the entries with the given level."""
    return [entry for entry in entries if entry.level == level.upper()]
````

- [ ] done

### 19. `feat(analyzer): add normalize_message`
Add to the bottom of `loglens/analyzer.py`:

````python


def normalize_message(message):
    """Replace numbers so similar messages group together."""
    return re.sub(r"\d+", "<n>", message)
````

- [ ] done

### 20. `feat(analyzer): add top_messages`
Add to the bottom of `loglens/analyzer.py`:

````python


def top_messages(entries, n=5):
    """Return the n most common error messages as (message, count) pairs."""
    counter = Counter(normalize_message(e.message) for e in entries if e.is_error)
    return counter.most_common(n)
````

- [ ] done

### 21. `feat(analyzer): detect repeated failures`
Add to the bottom of `loglens/analyzer.py`:

````python


def find_repeated_failures(entries, threshold=3):
    """Return error messages that happen at least `threshold` times."""
    counter = Counter(normalize_message(e.message) for e in entries if e.is_error)
    return {msg: count for msg, count in counter.items() if count >= threshold}
````

- [ ] done

### 22. `feat(analyzer): add errors_per_hour`
Add to the bottom of `loglens/analyzer.py`:

````python


def errors_per_hour(entries):
    """Return a dict like {"2026-12-01 09:00": 5} of errors per hour."""
    hours = Counter(
        e.timestamp.strftime("%Y-%m-%d %H:00") for e in entries if e.is_error
    )
    return dict(hours)
````

- [ ] done

### 23. `feat(analyzer): add busiest_hour`
Add to the bottom of `loglens/analyzer.py`:

````python


def busiest_hour(entries):
    """Return the hour with the most errors, or None if there are none."""
    per_hour = errors_per_hour(entries)
    if not per_hour:
        return None
    return max(per_hour, key=per_hour.get)
````

- [ ] done

### 24. `feat(analyzer): add time_range`
Add to the bottom of `loglens/analyzer.py`:

````python


def time_range(entries):
    """Return (first, last) timestamps, or None for an empty log."""
    stamps = [entry.timestamp for entry in entries]
    if not stamps:
        return None
    return min(stamps), max(stamps)
````

- [ ] done

### 25. `feat(analyzer): add error burst detection`
Add to the bottom of `loglens/analyzer.py`:

````python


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
````

- [ ] done

### 26. `feat(analyzer): add error_rate`
Add to the bottom of `loglens/analyzer.py`:

````python


def error_rate(entries):
    """Return the percentage of entries that are errors."""
    entries = list(entries)
    if not entries:
        return 0.0
    return round(count_errors(entries) / len(entries) * 100, 2)
````

- [ ] done

### 27. `feat(analyzer): add summarize`
Add to the bottom of `loglens/analyzer.py`:

````python


def summarize(entries, threshold=3, top=5):
    """Build one summary dict that the reports are made from."""
    entries = list(entries)
    return {
        "total": len(entries),
        "levels": dict(count_by_level(entries)),
        "errors": count_errors(entries),
        "warnings": count_warnings(entries),
        "error_rate": error_rate(entries),
        "top_errors": top_messages(entries, top),
        "repeated_failures": find_repeated_failures(entries, threshold),
        "busiest_hour": busiest_hour(entries),
        "bursts": [t.strftime(TIME_FORMAT) for t in find_error_bursts(entries)],
    }
````

- [ ] done

### 28. `feat(analyzer): add unique error count to summary`
Add to the bottom of `loglens/analyzer.py`:

````python


def unique_error_count(entries):
    """Count how many different error messages exist (numbers ignored)."""
    return len({normalize_message(e.message) for e in entries if e.is_error})
````
In `loglens/analyzer.py`, find:

````python
        "errors": count_errors(entries),
````

Replace with:

````python
        "errors": count_errors(entries),
        "unique_errors": unique_error_count(entries),
````

- [ ] done

## Phase 4: Reports

### 29. `feat(reports): add basic text report`
New file `loglens/reports.py`:

````python
import csv
import json

from loglens.parser import TIME_FORMAT


def format_text_report(summary):
    """Build a plain-text report from an analyzer summary."""
    lines = [
        "=" * 40,
        "LogLens Report",
        "=" * 40,
        f"Total entries : {summary['total']}",
        f"Errors        : {summary['errors']}",
        f"Unique errors : {summary['unique_errors']}",
        f"Warnings      : {summary['warnings']}",
        f"Error rate    : {summary['error_rate']}%",
    ]
    return "\n".join(lines)
````

- [ ] done

### 30. `feat(reports): add level breakdown to text report`
In `loglens/reports.py`, paste inside `format_text_report()` just above its `return` line:

````python
    lines.append("")
    lines.append("Levels:")
    for level, count in summary["levels"].items():
        lines.append(f"  {level:<9} {count}")
````

- [ ] done

### 31. `feat(reports): add top errors section`
In `loglens/reports.py`, paste inside `format_text_report()` just above its `return` line:

````python
    lines.append("")
    lines.append("Top errors:")
    for message, count in summary["top_errors"]:
        lines.append(f"  {count:>4}x  {message}")
````

- [ ] done

### 32. `feat(reports): add repeated failures section`
In `loglens/reports.py`, paste inside `format_text_report()` just above its `return` line:

````python
    lines.append("")
    lines.append("Repeated failures:")
    if summary["repeated_failures"]:
        for message, count in summary["repeated_failures"].items():
            lines.append(f"  {count:>4}x  {message}")
    else:
        lines.append("  none")
````

- [ ] done

### 33. `feat(reports): add busiest hour and bursts`
In `loglens/reports.py`, paste inside `format_text_report()` just above its `return` line:

````python
    lines.append("")
    lines.append(f"Busiest hour : {summary['busiest_hour'] or 'n/a'}")
    lines.append(f"Error bursts : {len(summary['bursts'])}")
````

- [ ] done

### 34. `feat(reports): add JSON report`
Add to the bottom of `loglens/reports.py`:

````python


def to_json(summary):
    """Return the summary as pretty JSON."""
    return json.dumps(summary, indent=2)
````

- [ ] done

### 35. `feat(reports): add write_file helper`
Add to the bottom of `loglens/reports.py`:

````python


def write_file(path, content):
    """Write text to a file with a trailing newline."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(content + "\n")
````

- [ ] done

### 36. `feat(reports): add CSV export for errors`
Add to the bottom of `loglens/reports.py`:

````python


def save_errors_csv(entries, path):
    """Save every ERROR and CRITICAL entry to a CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "level", "message"])
        for entry in entries:
            if entry.is_error:
                writer.writerow(
                    [entry.timestamp.strftime(TIME_FORMAT), entry.level, entry.message]
                )
````

- [ ] done

### 37. `feat(reports): add markdown report`
Add to the bottom of `loglens/reports.py`:

````python


def format_markdown_report(summary):
    """Build a Markdown report from an analyzer summary."""
    lines = [
        "# LogLens Report",
        "",
        f"- **Total entries:** {summary['total']}",
        f"- **Errors:** {summary['errors']}",
        f"- **Warnings:** {summary['warnings']}",
        f"- **Error rate:** {summary['error_rate']}%",
        "",
        "## Levels",
        "",
        "| Level | Count |",
        "|---|---|",
    ]
    for level, count in summary["levels"].items():
        lines.append(f"| {level} | {count} |")
    return "\n".join(lines)
````

- [ ] done

### 38. `feat(reports): add errors sections to markdown report`
In `loglens/reports.py`, paste inside `format_markdown_report()` just above its `return` line:

````python
    lines += ["", "## Top errors", ""]
    for message, count in summary["top_errors"]:
        lines.append(f"- `{message}`: {count}x")
    lines += ["", "## Repeated failures", ""]
    if summary["repeated_failures"]:
        for message, count in summary["repeated_failures"].items():
            lines.append(f"- `{message}`: {count}x")
    else:
        lines.append("None found.")
````

- [ ] done

### 39. `feat(reports): add generate_report dispatcher`
Add to the bottom of `loglens/reports.py`:

````python


def generate_report(summary, fmt="text"):
    """Return the report as text, json or markdown."""
    if fmt == "text":
        return format_text_report(summary)
    if fmt == "json":
        return to_json(summary)
    if fmt == "markdown":
        return format_markdown_report(summary)
    raise ValueError(f"unknown report format: {fmt}")
````

- [ ] done

## Phase 5: CLI

### 40. `feat(cli): add cli skeleton with logfile argument`
New file `loglens/cli.py`:

````python
import argparse
import sys

from loglens.parser import read_log_file


def build_parser():
    parser = argparse.ArgumentParser(prog="loglens", description="Smart log analyzer")
    parser.add_argument("logfile", help="path to the log file")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    entries = list(read_log_file(args.logfile))
    print(f"Parsed {len(entries)} entries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
````

- [ ] done

### 41. `feat(cli): add --version flag`
In `loglens/cli.py`, find:

````python
from loglens.parser import read_log_file
````

Replace with:

````python
from loglens import __version__
from loglens.parser import read_log_file
````
In `loglens/cli.py`, find:

````python
    return parser
````

Replace with:

````python
    parser.add_argument("--version", action="version", version=f"loglens {__version__}")
    return parser
````

- [ ] done

### 42. `feat(cli): print the text report`
In `loglens/cli.py`, find:

````python
from loglens.parser import read_log_file
````

Replace with:

````python
from loglens.analyzer import summarize
from loglens.parser import read_log_file
from loglens.reports import generate_report
````
In `loglens/cli.py`, find:

````python
    print(f"Parsed {len(entries)} entries")
````

Replace with:

````python
    summary = summarize(entries)
    print(generate_report(summary, "text"))
````

- [ ] done

### 43. `feat(cli): add --format option`
In `loglens/cli.py`, find:

````python
    return parser
````

Replace with:

````python
    parser.add_argument(
        "-f", "--format", choices=["text", "json", "markdown"], default="text",
        help="report format (default: text)",
    )
    return parser
````
In `loglens/cli.py`, find:

````python
generate_report(summary, "text")
````

Replace with:

````python
generate_report(summary, args.format)
````

- [ ] done

### 44. `feat(cli): add --output option`
In `loglens/cli.py`, find:

````python
from loglens.reports import generate_report
````

Replace with:

````python
from loglens.reports import generate_report, write_file
````
In `loglens/cli.py`, find:

````python
    return parser
````

Replace with:

````python
    parser.add_argument("-o", "--output", help="write the report to this file")
    return parser
````
In `loglens/cli.py`, find:

````python
    print(generate_report(summary, args.format))
````

Replace with:

````python
    report = generate_report(summary, args.format)
    if args.output:
        write_file(args.output, report)
        print(f"Report saved to {args.output}")
    else:
        print(report)
````

- [ ] done

### 45. `feat(cli): add --level filter`
In `loglens/cli.py`, find:

````python
from loglens.analyzer import summarize
from loglens.parser import read_log_file
````

Replace with:

````python
from loglens.analyzer import filter_by_level, summarize
from loglens.parser import LEVELS, read_log_file
````
In `loglens/cli.py`, find:

````python
    return parser
````

Replace with:

````python
    parser.add_argument(
        "-l", "--level", type=str.upper, choices=LEVELS,
        help="only analyze entries of this level",
    )
    return parser
````
In `loglens/cli.py`, find:

````python
    summary = summarize(entries)
````

Replace with:

````python
    if args.level:
        entries = filter_by_level(entries, args.level)
    summary = summarize(entries)
````

- [ ] done

### 46. `feat(cli): add --threshold for repeated failures`
In `loglens/cli.py`, find:

````python
    return parser
````

Replace with:

````python
    parser.add_argument(
        "-t", "--threshold", type=int, default=3,
        help="repeats needed to flag a repeated failure (default: 3)",
    )
    return parser
````
In `loglens/cli.py`, find:

````python
    summary = summarize(entries)
````

Replace with:

````python
    summary = summarize(entries, threshold=args.threshold)
````

- [ ] done

### 47. `feat(cli): add --csv export`
In `loglens/cli.py`, find:

````python
from loglens.reports import generate_report, write_file
````

Replace with:

````python
from loglens.reports import generate_report, save_errors_csv, write_file
````
In `loglens/cli.py`, find:

````python
    return parser
````

Replace with:

````python
    parser.add_argument("--csv", metavar="PATH", help="export errors to a CSV file")
    return parser
````
In `loglens/cli.py`, find:

````python
    return 0
````

Replace with:

````python
    if args.csv:
        save_errors_csv(entries, args.csv)
        print(f"Errors exported to {args.csv}")
    return 0
````

- [ ] done

### 48. `fix(cli): handle missing log file`
In `loglens/cli.py`, find:

````python
    entries = list(read_log_file(args.logfile))
````

Replace with:

````python
    try:
        entries = list(read_log_file(args.logfile))
    except FileNotFoundError:
        print(f"loglens: file not found: {args.logfile}", file=sys.stderr)
        return 1
````

- [ ] done

### 49. `feat(cli): support python -m loglens`
New file `loglens/__main__.py`:

````python
import sys

from loglens.cli import main

sys.exit(main())
````

- [ ] done

## Phase 6: Tests

### 50. `test: add sample log file`
New file `samples/app.log`:

````text
2026-12-01 09:00:01 INFO Server started on port 8000
2026-12-01 09:00:05 INFO User login: id=101
2026-12-01 09:03:12 WARNING Slow response: 1200ms
2026-12-01 09:10:44 ERROR Database connection failed: timeout after 30s
2026-12-01 09:10:49 ERROR Database connection failed: timeout after 31s
2026-12-01 09:10:55 ERROR Database connection failed: timeout after 30s
2026-12-01 09:11:02 ERROR Database connection failed: timeout after 29s
2026-12-01 09:11:10 ERROR Database connection failed: timeout after 30s
2026-12-01 09:15:00 INFO Retrying database connection
2026-12-01 09:15:03 INFO Database connection restored
2026-12-01 10:02:18 WARNING Disk usage at 85%
2026-12-01 10:30:41 ERROR Payment failed for order 5521
2026-12-01 10:45:09 WARNING Slow response: 2300ms
2026-12-01 11:05:33 ERROR Payment failed for order 5530
2026-12-01 11:20:00 DEBUG Cache cleared
2026-12-01 11:42:27 ERROR Payment failed for order 5544
2026-12-01 12:00:00 CRITICAL Out of memory, restarting worker
2026-12-01 12:00:05 INFO Worker restarted
this line is not a log line
2026-12-01 12:30:15 WARNING Slow response: 900ms
````

- [ ] done

> Checkpoint: run `python -m loglens samples/app.log` now. If it prints a report, steps 1-50 are correct.

### 51. `test: add tests package`
New file `tests/__init__.py`:

````python
# tests for LogLens
````

- [ ] done

### 52. `test: add shared fixtures`
New file `tests/conftest.py`:

````python
from pathlib import Path

import pytest

from loglens.parser import read_log_file

SAMPLE = Path(__file__).resolve().parent.parent / "samples" / "app.log"


@pytest.fixture
def entries():
    return list(read_log_file(SAMPLE))


@pytest.fixture
def sample_path():
    return str(SAMPLE)
````

- [ ] done

### 53. `test(parser): test valid and invalid lines`
New file `tests/test_parser.py`:

````python
from loglens.parser import is_valid_level, parse_line, parse_lines


def test_parse_valid_line():
    entry = parse_line("2026-12-01 09:00:01 INFO Server started")
    assert entry.level == "INFO"
    assert entry.message == "Server started"
    assert entry.timestamp.year == 2026


def test_parse_invalid_line_returns_none():
    assert parse_line("not a log line") is None
    assert parse_line("") is None
````

- [ ] done

### 54. `test(parser): test parse_lines and is_valid_level`
Add to the bottom of `tests/test_parser.py`:

````python


def test_parse_lines_skips_invalid():
    lines = [
        "2026-12-01 09:00:01 INFO ok",
        "garbage",
        "2026-12-01 09:00:02 ERROR boom",
    ]
    assert [e.level for e in parse_lines(lines)] == ["INFO", "ERROR"]


def test_is_valid_level():
    assert is_valid_level("ERROR")
    assert is_valid_level("warning")
    assert not is_valid_level("LOUD")
````

- [ ] done

### 55. `test(parser): test reading the sample file`
Add to the bottom of `tests/test_parser.py`:

````python


def test_read_sample_file(entries):
    assert len(entries) == 19


def test_entry_flags(entries):
    critical = [e for e in entries if e.level == "CRITICAL"][0]
    assert critical.is_error
    assert not critical.is_warning
````

- [ ] done

### 56. `test(analyzer): test level counts`
New file `tests/test_analyzer.py`:

````python
from datetime import datetime

from loglens import analyzer


def test_count_by_level(entries):
    levels = analyzer.count_by_level(entries)
    assert levels["ERROR"] == 8
    assert levels["INFO"] == 5


def test_count_errors_includes_critical(entries):
    assert analyzer.count_errors(entries) == 9


def test_count_warnings(entries):
    assert analyzer.count_warnings(entries) == 4


def test_filter_by_level(entries):
    assert len(analyzer.filter_by_level(entries, "debug")) == 1
````

- [ ] done

### 57. `test(analyzer): test normalize_message and top_messages`
Add to the bottom of `tests/test_analyzer.py`:

````python


def test_normalize_message():
    msg = "Payment failed for order 5521"
    assert analyzer.normalize_message(msg) == "Payment failed for order <n>"


def test_top_messages(entries):
    top = analyzer.top_messages(entries, n=1)
    assert top == [("Database connection failed: timeout after <n>s", 5)]
````

- [ ] done

### 58. `test(analyzer): test repeated failures and bursts`
Add to the bottom of `tests/test_analyzer.py`:

````python


def test_find_repeated_failures(entries):
    repeated = analyzer.find_repeated_failures(entries, threshold=3)
    assert repeated["Payment failed for order <n>"] == 3
    assert repeated["Database connection failed: timeout after <n>s"] == 5
    assert len(repeated) == 2


def test_find_error_bursts(entries):
    bursts = analyzer.find_error_bursts(entries, window_minutes=5, threshold=5)
    assert bursts == [datetime(2026, 12, 1, 9, 10, 44)]
````

- [ ] done

### 59. `test(analyzer): test busiest hour, time range and error rate`
Add to the bottom of `tests/test_analyzer.py`:

````python


def test_busiest_hour(entries):
    assert analyzer.busiest_hour(entries) == "2026-12-01 09:00"


def test_time_range(entries):
    first, last = analyzer.time_range(entries)
    assert first == datetime(2026, 12, 1, 9, 0, 1)
    assert last == datetime(2026, 12, 1, 12, 30, 15)


def test_error_rate(entries):
    assert analyzer.error_rate(entries) == 47.37
    assert analyzer.error_rate([]) == 0.0
````

- [ ] done

### 60. `test(reports): test text and markdown reports`
New file `tests/test_reports.py`:

````python
import json

import pytest

from loglens.analyzer import summarize
from loglens.reports import (
    format_markdown_report,
    format_text_report,
    generate_report,
    save_errors_csv,
    to_json,
)


def test_text_report(entries):
    report = format_text_report(summarize(entries))
    assert "LogLens Report" in report
    assert "Total entries : 19" in report
    assert "Repeated failures:" in report


def test_markdown_report(entries):
    report = format_markdown_report(summarize(entries))
    assert report.startswith("# LogLens Report")
    assert "| ERROR | 8 |" in report
````

- [ ] done

### 61. `test(reports): test JSON, CSV and unknown format`
Add to the bottom of `tests/test_reports.py`:

````python


def test_json_report(entries):
    data = json.loads(to_json(summarize(entries)))
    assert data["errors"] == 9
    assert data["warnings"] == 4


def test_csv_export(entries, tmp_path):
    out = tmp_path / "errors.csv"
    save_errors_csv(entries, str(out))
    rows = out.read_text().strip().splitlines()
    assert rows[0] == "timestamp,level,message"
    assert len(rows) == 10


def test_unknown_format_raises(entries):
    with pytest.raises(ValueError):
        generate_report(summarize(entries), "pdf")
````

- [ ] done

### 62. `test(cli): test text and JSON output`
New file `tests/test_cli.py`:

````python
import json

from loglens.cli import main


def test_cli_text_output(sample_path, capsys):
    assert main([sample_path]) == 0
    assert "LogLens Report" in capsys.readouterr().out


def test_cli_json_output(sample_path, capsys):
    assert main([sample_path, "-f", "json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["total"] == 19
````

- [ ] done

### 63. `test(cli): test missing file, --output and --level`
Add to the bottom of `tests/test_cli.py`:

````python


def test_cli_missing_file(capsys):
    assert main(["does-not-exist.log"]) == 1
    assert "file not found" in capsys.readouterr().err


def test_cli_output_file(sample_path, tmp_path):
    out = tmp_path / "report.txt"
    assert main([sample_path, "-o", str(out)]) == 0
    assert "LogLens Report" in out.read_text()


def test_cli_level_filter(sample_path, capsys):
    assert main([sample_path, "-l", "warning", "-f", "json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["total"] == 4
````

- [ ] done

> Checkpoint: run `python -m pytest`. You should see 27 passed.

## Phase 7: Polish and release

### 64. `docs: add module docstring to analyzer`
Add at the very top of `loglens/analyzer.py`:

````python
"""Analysis helpers: count, group and detect problems in log entries."""
````

- [ ] done

### 65. `docs: add module docstring to reports`
Add at the very top of `loglens/reports.py`:

````python
"""Report builders: text, JSON, Markdown and CSV output."""
````

- [ ] done

### 66. `docs: add module docstring to cli`
Add at the very top of `loglens/cli.py`:

````python
"""Command-line interface for LogLens."""
````

- [ ] done

### 67. `docs: add usage section to readme`
Add to the bottom of `README.md`:

````markdown

## Usage

```bash
python -m loglens samples/app.log
python -m loglens samples/app.log -f markdown -o report.md
python -m loglens samples/app.log -l error --threshold 2
python -m loglens samples/app.log --csv errors.csv
```

| Flag | What it does |
|---|---|
| `-f`, `--format` | `text` (default), `json` or `markdown` |
| `-o`, `--output` | save the report to a file |
| `-l`, `--level` | only analyze one level, like `error` |
| `-t`, `--threshold` | repeats needed to flag a repeated failure |
| `--csv` | export all errors to a CSV file |
````

- [ ] done

### 68. `docs: add log format to readme`
Add to the bottom of `README.md`:

````markdown

## Log format

LogLens reads lines like this and skips everything else:

```
2026-12-01 09:10:44 ERROR Database connection failed: timeout after 30s
```

Supported levels: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`.
````

- [ ] done

### 69. `docs: add example output to readme`
Add to the bottom of `README.md`:

````markdown

## Example output

```
========================================
LogLens Report
========================================
Total entries : 19
Errors        : 9
Unique errors : 3
Warnings      : 4
Error rate    : 47.37%

Levels:
  INFO      5
  WARNING   4
  ERROR     8
  DEBUG     1
  CRITICAL  1

Top errors:
     5x  Database connection failed: timeout after <n>s
     3x  Payment failed for order <n>
     1x  Out of memory, restarting worker

Repeated failures:
     5x  Database connection failed: timeout after <n>s
     3x  Payment failed for order <n>

Busiest hour : 2026-12-01 09:00
Error bursts : 1
```
````

- [ ] done

### 70. `docs: add running tests section to readme`
Add to the bottom of `README.md`:

````markdown

## Running tests

```bash
pip install -r requirements.txt
python -m pytest
```
````

- [ ] done

### 71. `docs: add roadmap to readme`
Add to the bottom of `README.md`:

````markdown

## Roadmap

- [ ] Support more log formats (JSON logs, syslog)
- [ ] Read logs from stdin
- [ ] Filter by date range
- [ ] Colored terminal output
````

- [ ] done

### 72. `docs: add changelog`
New file `CHANGELOG.md`:

````markdown
# Changelog

## 1.0.0

- Parse log files with timestamps and levels
- Count errors and warnings, find top errors and repeated failures
- Detect error bursts and the busiest hour
- Text, JSON, Markdown and CSV reports
- Command-line interface with filters
````

- [ ] done

### 73. `chore: bump version to 1.0.0`
In `loglens/__init__.py`, find:

````python
__version__ = "0.1.0"
````

Replace with:

````python
__version__ = "1.0.0"
````
In `pyproject.toml`, find:

````toml
version = "0.1.0"
````

Replace with:

````toml
version = "1.0.0"
````

- [ ] done


---

## After step 73

```bash
git tag v1.0.0
git push --tags
```

Then on GitHub: add the topics `python`, `log-analyzer`, `cli` and write a one-line description. Pin the repo on your profile.

## Extra commits later (all still useful)

- Open an issue for each roadmap item in the README, then close it with a real commit.
- One branch per feature, then a pull request and merge. That is extra PR activity on your graph.
- Add a test for every new feature as its own commit.
