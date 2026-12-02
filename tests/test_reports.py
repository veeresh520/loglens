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
