"""Report builders: text, JSON, Markdown and CSV output."""

import csv
import json

from loglens.colors import colorize
from loglens.parser import TIME_FORMAT


def format_text_report(summary, color=False):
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
        f"First entry   : {summary['first_seen'] or 'n/a'}",
        f"Last entry    : {summary['last_seen'] or 'n/a'}",
    ]
    lines.append("")
    lines.append("Levels:")
    for level, count in summary["levels"].items():
        label = f"{level:<9}"
        if color:
            label = colorize(label, level)
        lines.append(f"  {label} {count}")
    lines.append("")
    lines.append("Top errors:")
    for message, count in summary["top_errors"]:
        lines.append(f"  {count:>4}x  {message}")
    lines.append("")
    lines.append("Repeated failures:")
    if summary["repeated_failures"]:
        for message, count in summary["repeated_failures"].items():
            lines.append(f"  {count:>4}x  {message}")
    else:
        lines.append("  none")
    lines.append("")
    lines.append(f"Busiest hour : {summary['busiest_hour'] or 'n/a'}")
    lines.append(f"Error bursts : {len(summary['bursts'])}")
    return "\n".join(lines)


def to_json(summary):
    """Return the summary as pretty JSON."""
    return json.dumps(summary, indent=2)


def write_file(path, content):
    """Write text to a file with a trailing newline."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(content + "\n")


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


def format_markdown_report(summary):
    """Build a Markdown report from an analyzer summary."""
    lines = [
        "# LogLens Report",
        "",
        f"- **Total entries:** {summary['total']}",
        f"- **Errors:** {summary['errors']}",
        f"- **Warnings:** {summary['warnings']}",
        f"- **Error rate:** {summary['error_rate']}%",
        f"- **First entry:** {summary['first_seen'] or 'n/a'}",
        f"- **Last entry:** {summary['last_seen'] or 'n/a'}",
        "",
        "## Levels",
        "",
        "| Level | Count |",
        "|---|---|",
    ]
    for level, count in summary["levels"].items():
        lines.append(f"| {level} | {count} |")
    lines += ["", "## Top errors", ""]
    for message, count in summary["top_errors"]:
        lines.append(f"- `{message}`: {count}x")
    lines += ["", "## Repeated failures", ""]
    if summary["repeated_failures"]:
        for message, count in summary["repeated_failures"].items():
            lines.append(f"- `{message}`: {count}x")
    else:
        lines.append("None found.")
    return "\n".join(lines)


def generate_report(summary, fmt="text", color=False):
    """Return the report as text, json or markdown."""
    if fmt == "text":
        return format_text_report(summary, color=color)
    if fmt == "json":
        return to_json(summary)
    if fmt == "markdown":
        return format_markdown_report(summary)
    raise ValueError(f"unknown report format: {fmt}")
