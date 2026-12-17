"""Read CSV or XLSX files into a pandas DataFrame where every cell is a string."""

from pathlib import Path

import pandas as pd

# Tried in this order. latin-1 never fails, so it works as the last fallback.
ENCODINGS = ["utf-8-sig", "latin-1"]


def detect_encoding(path: Path) -> str:
    raw = path.read_bytes()
    for encoding in ENCODINGS:
        try:
            raw.decode(encoding)
            return encoding
        except UnicodeDecodeError:
            continue
    return "latin-1"


def detect_separator(first_line: str) -> str:
    """Brazilian Excel exports use ';'. Pick whichever appears more in the header."""
    return ";" if first_line.count(";") > first_line.count(",") else ","


def normalize_header(name: str) -> str:
    """' Birth Date ' -> 'birth_date'"""
    return "_".join(str(name).strip().lower().split())


def read_table(path: str | Path) -> tuple[pd.DataFrame, dict]:
    """Load the file and return (dataframe, info about how it was read)."""
    path = Path(path)
    suffix = path.suffix.lower()

    if suffix == ".csv":
        encoding = detect_encoding(path)
        with open(path, encoding=encoding) as file:
            separator = detect_separator(file.readline())
        df = pd.read_csv(path, sep=separator, encoding=encoding, dtype=str, keep_default_na=False)
        info = {"format": "csv", "encoding": encoding, "separator": separator}
    elif suffix in (".xlsx", ".xlsm"):
        df = pd.read_excel(path, dtype=str, keep_default_na=False)
        info = {"format": "xlsx", "encoding": None, "separator": None}
    else:
        raise ValueError(f"Unsupported file type: {suffix} (use .csv or .xlsx)")

    df = df.fillna("")
    df.columns = [normalize_header(column) for column in df.columns]
    return df, info
