"""Functions that fix formatting problems. They never reject a row, only tidy values.

If a value cannot be fixed (e.g. a date in an unknown format) it is returned
unchanged, and the validators decide later whether it is an error.
"""

import re
from datetime import datetime

import pandas as pd

LOWERCASE_NAME_PARTS = {"da", "de", "do", "das", "dos", "e"}
DATE_FORMATS = ["%d/%m/%Y", "%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%d-%m-%Y"]


def collapse_spaces(value: str) -> str:
    """'  Maria   Silva ' -> 'Maria Silva'"""
    return " ".join(str(value).split())


def strip_whitespace(df: pd.DataFrame) -> pd.DataFrame:
    return df.map(collapse_spaces)


def drop_empty_rows(df: pd.DataFrame, ignore: tuple = ("source_row",)) -> tuple[pd.DataFrame, int]:
    """Remove rows where every cell is empty. Returns the new frame and how many were removed.

    Columns in `ignore` (our own helper columns) are not considered.
    """
    data_columns = [c for c in df.columns if c not in ignore]
    is_empty = (df[data_columns] == "").all(axis=1)
    return df[~is_empty], int(is_empty.sum())


def normalize_name(value: str) -> str:
    """'MARIA DA silva' -> 'Maria da Silva'"""
    words = collapse_spaces(value).lower().split(" ")
    result = []
    for position, word in enumerate(words):
        if position > 0 and word in LOWERCASE_NAME_PARTS:
            result.append(word)
        else:
            result.append(word.capitalize())
    return " ".join(result)


def only_digits(value: str) -> str:
    """'123.456.789-09' -> '12345678909'"""
    return re.sub(r"\D", "", str(value))


def normalize_phone(value: str) -> str:
    """'+55 (11) 98765-4321' -> '11987654321' (removes symbols and the country code)."""
    digits = only_digits(value)
    if digits.startswith("55") and len(digits) in (12, 13):
        digits = digits[2:]
    return digits


def normalize_cep(value: str) -> str:
    """'01310100' or '01310.100' -> '01310-100'"""
    digits = only_digits(value)
    if len(digits) == 8:
        return f"{digits[:5]}-{digits[5:]}"
    return str(value)


def parse_date(value: str) -> str:
    """'25/12/1990' or '1990-12-25' -> '1990-12-25' (ISO). Unknown formats are kept as-is."""
    value = str(value).strip()
    for date_format in DATE_FORMATS:
        try:
            return datetime.strptime(value, date_format).date().isoformat()
        except ValueError:
            continue
    return value


def parse_br_number(value: str) -> float | str:
    """'R$ 1.234,56' -> 1234.56. Values that are not numbers are kept as-is.

    Rule: when both '.' and ',' appear, the LAST one is the decimal separator.
    A lone ',' is decimal (Brazilian style). A lone '.' is a thousands separator
    only when it looks like '1.234' or '1.234.567'.
    """
    text = str(value).replace("R$", "").replace(" ", "")
    if text == "":
        return value

    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")  # 1.234,56
        else:
            text = text.replace(",", "")  # 1,234.56
    elif "," in text:
        text = text.replace(",", ".")  # 1234,56
    elif re.fullmatch(r"-?\d{1,3}(\.\d{3})+", text):
        text = text.replace(".", "")  # 1.234

    try:
        return round(float(text), 2)
    except ValueError:
        return value


def lower(value: str) -> str:
    return str(value).lower()


# Name used in the rules file -> function that cleans one cell.
CLEANERS = {
    "name": normalize_name,
    "lower": lower,
    "digits": only_digits,
    "phone": normalize_phone,
    "cep": normalize_cep,
    "date": parse_date,
    "number": parse_br_number,
}


def apply_cleaners(df: pd.DataFrame, cleaners: dict[str, str]) -> pd.DataFrame:
    """Apply the cleaner configured for each column. Empty cells stay empty."""
    df = df.copy()
    for column, cleaner_name in cleaners.items():
        if column not in df.columns:
            continue
        if cleaner_name not in CLEANERS:
            raise ValueError(f"Unknown cleaner '{cleaner_name}' for column '{column}'")
        df[column] = df[column].map(lambda v, name=cleaner_name: _clean_cell(v, name))
    return df


def _clean_cell(value, cleaner_name: str):
    if value == "":
        return ""
    return CLEANERS[cleaner_name](value)
