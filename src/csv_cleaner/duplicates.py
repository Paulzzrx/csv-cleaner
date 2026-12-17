"""Find rows that repeat a CPF or an e-mail that already appeared earlier in the file."""

import pandas as pd


def find_duplicates(df: pd.DataFrame, keys: list[str]) -> list[dict]:
    """The first occurrence is kept; every later repetition becomes an error.

    Values are compared after cleaning, so '123.456.789-09' and '12345678909'
    (or 'Ana@Mail.com' and 'ana@mail.com') count as the same customer.
    """
    errors = []
    for column in keys:
        if column not in df.columns:
            continue
        first_seen: dict[str, int] = {}
        for _, row in df.iterrows():
            value = str(row[column])
            if value == "":
                continue
            row_number = int(row["source_row"])
            if value in first_seen:
                errors.append(
                    {
                        "row": row_number,
                        "column": column,
                        "rule": "duplicate",
                        "message": f"duplicate {column} (first seen in row {first_seen[value]})",
                        "value": value,
                    }
                )
            else:
                first_seen[value] = row_number
    return errors
