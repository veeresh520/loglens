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


def test_normalize_message():
    msg = "Payment failed for order 5521"
    assert analyzer.normalize_message(msg) == "Payment failed for order <n>"


def test_top_messages(entries):
    top = analyzer.top_messages(entries, n=1)
    assert top == [("Database connection failed: timeout after <n>s", 5)]


def test_find_repeated_failures(entries):
    repeated = analyzer.find_repeated_failures(entries, threshold=3)
    assert repeated["Payment failed for order <n>"] == 3
    assert repeated["Database connection failed: timeout after <n>s"] == 5
    assert len(repeated) == 2


def test_find_error_bursts(entries):
    bursts = analyzer.find_error_bursts(entries, window_minutes=5, threshold=5)
    assert bursts == [datetime(2026, 12, 1, 9, 10, 44)]


def test_busiest_hour(entries):
    assert analyzer.busiest_hour(entries) == "2026-12-01 09:00"


def test_time_range(entries):
    first, last = analyzer.time_range(entries)
    assert first == datetime(2026, 12, 1, 9, 0, 1)
    assert last == datetime(2026, 12, 1, 12, 30, 15)


def test_error_rate(entries):
    assert analyzer.error_rate(entries) == 47.37
    assert analyzer.error_rate([]) == 0.0


def test_filter_by_date_range(entries):
    since = datetime(2026, 12, 1, 10, 0, 0)
    until = datetime(2026, 12, 1, 11, 59, 59)
    result = analyzer.filter_by_date_range(entries, since=since, until=until)
    levels = [e.level for e in result]
    assert levels == ["WARNING", "ERROR", "WARNING", "ERROR", "DEBUG", "ERROR"]


def test_filter_by_date_range_open_ended(entries):
    assert analyzer.filter_by_date_range(entries) == entries
    late = analyzer.filter_by_date_range(entries, since=datetime(2026, 12, 1, 12, 0, 0))
    assert len(late) == 3


def test_filter_min_level(entries):
    assert len(analyzer.filter_min_level(entries, "WARNING")) == 13
    assert len(analyzer.filter_min_level(entries, "critical")) == 1


def test_format_time_range(entries):
    span = analyzer.format_time_range(entries)
    assert span == ("2026-12-01 09:00:01", "2026-12-01 12:30:15")
    assert analyzer.format_time_range([]) == (None, None)
