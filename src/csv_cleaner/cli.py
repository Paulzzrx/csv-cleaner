"""Command-line entry point: `csv-cleaner samples/customers.csv --output out/`."""

import argparse
import sys

from csv_cleaner.config import load_rules
from csv_cleaner.pipeline import run


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="csv-cleaner",
        description="Clean and validate customer spreadsheets (CSV or XLSX).",
    )
    parser.add_argument("input", help="path to a .csv or .xlsx file")
    parser.add_argument("-r", "--rules", help="YAML rules file (default: built-in rules)")
    parser.add_argument(
        "-o", "--output", default="out", help="folder where results are written (default: out)"
    )
    return parser


def print_summary(summary: dict, paths: dict) -> None:
    details = summary["format"]
    if summary["encoding"]:
        details += f", {summary['encoding']}, sep '{summary['separator']}'"
    print(f"Input:              {summary['input_file']} ({details})")
    print(f"Rows read:          {summary['total_rows']}")
    print(f"Empty rows removed: {summary['empty_rows_removed']}")
    print(f"Clean rows:         {summary['clean_rows']}")
    print(f"Rejected rows:      {summary['rejected_rows']}")
    print(f"Duplicate rows:     {summary['duplicate_rows']}")
    print()
    print("Errors by rule:")
    for rule, count in summary["errors_by_rule"].items():
        print(f"  {rule:<12} {count}")
    print()
    print("Files written:")
    for path in paths.values():
        print(f"  {path}")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        rules = load_rules(args.rules)
        result = run(args.input, args.output, rules)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print_summary(result["summary"], result["paths"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
