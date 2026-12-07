from datetime import datetime

import pytest

from loglens import parser


def test_normalize_level_aliases():
    assert parser.normalize_level("warn") == "WARNING"
    assert parser.normalize_level("fatal") == "CRITICAL"
    assert parser.normalize_level("Error") == "ERROR"


def test_parse_json_timestamp_formats():
    expected = datetime(2026, 12, 2, 8, 10, 22)
    assert parser.parse_json_timestamp("2026-12-02T08:10:22") == expected
    assert parser.parse_json_timestamp("2026-12-02 08:10:22") == expected
    assert parser.parse_json_timestamp("2026-12-02T08:10:22Z") == expected


def test_parse_json_timestamp_invalid():
    with pytest.raises(ValueError):
        parser.parse_json_timestamp("soon")


def test_parse_json_line_valid():
    line = '{"timestamp": "2026-12-02T08:10:22", "level": "error", "message": "Upstream timeout"}'
    entry = parser.parse_json_line(line)
    assert entry.level == "ERROR"
    assert entry.message == "Upstream timeout"
    assert entry.timestamp == datetime(2026, 12, 2, 8, 10, 22)


@pytest.mark.parametrize("line", [
    "not json",
    "[1, 2]",
    '{"level": "info"}',
    '{"timestamp": "2026-12-02T08:10:22", "level": "loud", "message": "x"}',
    "",
])
def test_parse_json_line_invalid(line):
    assert parser.parse_json_line(line) is None


def test_detect_format():
    assert parser.detect_format('{"a": 1}') == "json"
    assert parser.detect_format("  {}") == "json"
    assert parser.detect_format("2026-12-01 09:00:01 INFO hi") == "text"


def test_parse_any_lines_mixed():
    lines = [
        "2026-12-02 08:00:00 INFO text line",
        '{"timestamp": "2026-12-02T08:00:01", "level": "warn", "message": "json line"}',
        "garbage",
    ]
    assert [e.level for e in parser.parse_any_lines(lines)] == ["INFO", "WARNING"]


def test_read_json_file(json_path):
    entries = list(parser.read_log_file(json_path, fmt="json"))
    assert len(entries) == 7
    assert [e.level for e in entries].count("ERROR") == 3
    assert entries[-2].level == "CRITICAL"


def test_read_json_file_auto(json_path):
    assert len(list(parser.read_log_file(json_path, fmt="auto"))) == 7


def test_json_file_read_as_text_is_empty(json_path):
    assert list(parser.read_log_file(json_path, fmt="text")) == []


def test_text_file_auto(sample_path):
    assert len(list(parser.read_log_file(sample_path, fmt="auto"))) == 19
