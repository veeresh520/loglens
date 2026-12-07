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


def test_reports_show_time_range(entries):
    summary = summarize(entries)
    assert "First entry   : 2026-12-01 09:00:01" in format_text_report(summary)
    assert "**Last entry:** 2026-12-01 12:30:15" in format_markdown_report(summary)


def test_text_report_color(entries):
    plain = format_text_report(summarize(entries))
    colored = format_text_report(summarize(entries), color=True)
    assert "\033[" not in plain
    assert "\033[31m" in colored
