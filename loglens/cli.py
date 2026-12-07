"""Command-line interface for LogLens."""

import argparse
import sys

from loglens import __version__
from loglens.analyzer import (
    filter_by_date_range,
    filter_by_level,
    filter_min_level,
    summarize,
)
from loglens.parser import LEVELS, parse_date_arg, read_log_file, read_stdin
from loglens.reports import generate_report, save_errors_csv, write_file


def date_arg(value):
    try:
        return parse_date_arg(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error))


def until_arg(value):
    try:
        return parse_date_arg(value, end_of_day=True)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error))


def build_parser():
    parser = argparse.ArgumentParser(prog="loglens", description="Smart log analyzer")
    parser.add_argument("logfile", help="path to the log file, or - to read from stdin")
    parser.add_argument("--version", action="version", version=f"loglens {__version__}")
    parser.add_argument(
        "-f", "--format", choices=["text", "json", "markdown"], default="text",
        help="report format (default: text)",
    )
    parser.add_argument("-o", "--output", help="write the report to this file")
    parser.add_argument(
        "-l", "--level", type=str.upper, choices=LEVELS,
        help="only analyze entries of this level",
    )
    parser.add_argument(
        "-t", "--threshold", type=int, default=3,
        help="repeats needed to flag a repeated failure (default: 3)",
    )
    parser.add_argument("--csv", metavar="PATH", help="export errors to a CSV file")
    parser.add_argument(
        "--since", type=date_arg, metavar="DATE",
        help="only entries at or after this date (YYYY-MM-DD [HH:MM[:SS]])",
    )
    parser.add_argument(
        "--until", type=until_arg, metavar="DATE",
        help="only entries at or before this date (a date alone means the whole day)",
    )
    parser.add_argument(
        "-n", "--top", type=int, default=5,
        help="how many top errors to list (default: 5)",
    )
    parser.add_argument(
        "--min-level", type=str.upper, choices=LEVELS,
        help="analyze this level and anything more severe",
    )
    parser.add_argument("--color", action="store_true", help="color the levels in the terminal")
    parser.add_argument(
        "-i", "--input-format", choices=["auto", "text", "json"], default="auto",
        help="log line format (default: auto)",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.logfile == "-":
            source = read_stdin(args.input_format)
        else:
            source = read_log_file(args.logfile, args.input_format)
        entries = list(source)
    except FileNotFoundError:
        print(f"loglens: file not found: {args.logfile}", file=sys.stderr)
        return 1
    if args.level:
        entries = filter_by_level(entries, args.level)
    if args.min_level:
        entries = filter_min_level(entries, args.min_level)
    entries = filter_by_date_range(entries, since=args.since, until=args.until)
    summary = summarize(entries, threshold=args.threshold, top=args.top)
    report = generate_report(summary, args.format, color=args.color and not args.output)
    if args.output:
        write_file(args.output, report)
        print(f"Report saved to {args.output}")
    else:
        print(report)
    if args.csv:
        save_errors_csv(entries, args.csv)
        print(f"Errors exported to {args.csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
