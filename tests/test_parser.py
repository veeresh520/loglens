from loglens.parser import is_valid_level, parse_line, parse_lines


def test_parse_valid_line():
    entry = parse_line("2026-12-01 09:00:01 INFO Server started")
    assert entry.level == "INFO"
    assert entry.message == "Server started"
    assert entry.timestamp.year == 2026


def test_parse_invalid_line_returns_none():
    assert parse_line("not a log line") is None
    assert parse_line("") is None
