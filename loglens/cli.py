import argparse
import sys

from loglens import __version__
from loglens.analyzer import summarize
from loglens.parser import read_log_file
from loglens.reports import generate_report


def build_parser():
    parser = argparse.ArgumentParser(prog="loglens", description="Smart log analyzer")
    parser.add_argument("logfile", help="path to the log file")
    parser.add_argument("--version", action="version", version=f"loglens {__version__}")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    entries = list(read_log_file(args.logfile))
    summary = summarize(entries)
    print(generate_report(summary, "text"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
