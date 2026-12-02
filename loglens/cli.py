import argparse
import sys

from loglens.parser import read_log_file


def build_parser():
    parser = argparse.ArgumentParser(prog="loglens", description="Smart log analyzer")
    parser.add_argument("logfile", help="path to the log file")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    entries = list(read_log_file(args.logfile))
    print(f"Parsed {len(entries)} entries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
