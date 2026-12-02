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
    lines.append("")
    lines.append("Levels:")
    for level, count in summary["levels"].items():
        lines.append(f"  {level:<9} {count}")
    return "\n".join(lines)
