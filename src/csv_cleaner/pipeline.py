"""The full run, step by step: read -> clean -> validate -> duplicates -> write."""

from pathlib import Path

from csv_cleaner.cleaners import apply_cleaners, drop_empty_rows, strip_whitespace
from csv_cleaner.duplicates import find_duplicates
from csv_cleaner.reader import read_table
from csv_cleaner.report import build_summary, split_rows, write_outputs
from csv_cleaner.validators import validate


def run(input_path: str | Path, output_dir: str | Path, rules: dict) -> dict:
    df, info = read_table(input_path)
    info["input_file"] = Path(input_path).name
    total_rows = len(df)

    # Remember the original line in the file (+2 = header line and 1-based count),
    # so error messages point to the row the user sees in Excel.
    df.insert(0, "source_row", range(2, total_rows + 2))

    data_columns = [c for c in df.columns if c != "source_row"]
    df[data_columns] = strip_whitespace(df[data_columns])
    df, empty_removed = drop_empty_rows(df)
    df = apply_cleaners(df, rules.get("cleaners", {}))

    errors = validate(df, rules)
    errors += find_duplicates(df, rules.get("duplicate_keys", []))

    clean, rejected = split_rows(df, errors)
    summary = build_summary(info, total_rows, empty_removed, clean, rejected, errors)
    paths = write_outputs(output_dir, clean, rejected, summary, errors)
    return {"summary": summary, "errors": errors, "paths": paths}
