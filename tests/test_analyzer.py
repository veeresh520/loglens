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
