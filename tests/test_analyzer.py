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
