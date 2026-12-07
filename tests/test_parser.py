import io
from datetime import datetime

import pytest

from loglens.parser import (
    is_valid_level,
    level_rank,
    parse_date_arg,
    parse_line,
    parse_lines,
    read_stdin,
)


def test_parse_valid_line():
    entry = parse_line("2026-12-01 09:00:01 INFO Server started")
    assert entry.level == "INFO"
    assert entry.message == "Server started"
    assert entry.timestamp.year == 2026


def test_parse_invalid_line_returns_none():
    assert parse_line("not a log line") is None
    assert parse_line("") is None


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


def test_read_sample_file(entries):
    assert len(entries) == 19


def test_entry_flags(entries):
    critical = [e for e in entries if e.level == "CRITICAL"][0]
    assert critical.is_error
    assert not critical.is_warning


def test_parse_date_arg_formats():
    assert parse_date_arg("2026-12-01") == datetime(2026, 12, 1)
    assert parse_date_arg("2026-12-01 10:30") == datetime(2026, 12, 1, 10, 30)
    assert parse_date_arg("2026-12-01 10:30:15") == datetime(2026, 12, 1, 10, 30, 15)


def test_parse_date_arg_invalid():
    with pytest.raises(ValueError):
        parse_date_arg("yesterday")


def test_parse_date_arg_end_of_day():
    assert parse_date_arg("2026-12-01", end_of_day=True) == datetime(2026, 12, 1, 23, 59, 59)
    assert parse_date_arg("2026-12-01 08:00", end_of_day=True) == datetime(2026, 12, 1, 8, 0)


def test_read_stdin(monkeypatch):
    fake = io.StringIO("2026-12-01 09:00:01 INFO hi\nnoise\n2026-12-01 09:00:02 ERROR bad\n")
    monkeypatch.setattr("sys.stdin", fake)
    assert [e.level for e in read_stdin()] == ["INFO", "ERROR"]


def test_level_rank_order():
    assert level_rank("DEBUG") < level_rank("INFO") < level_rank("ERROR")
    assert level_rank("critical") == 4
