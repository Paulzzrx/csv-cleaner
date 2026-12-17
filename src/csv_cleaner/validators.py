"""Validation rules. Each validator receives one cleaned value and returns True/False."""

import re
from datetime import date

import pandas as pd

EMAIL_PATTERN = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)*\.[a-z]{2,}$", re.IGNORECASE)
CEP_PATTERN = re.compile(r"^\d{5}-?\d{3}$")


def cpf_check_digit(digits: str) -> int:
    """Compute one CPF check digit from the digits before it.

    Multiply each digit by a decreasing weight (10, 9, 8... for the first check
    digit, 11, 10, 9... for the second), sum everything, and take the rest of the
    division by 11. Rest < 2 -> digit is 0, otherwise digit is 11 - rest.
    """
    first_weight = len(digits) + 1
    total = sum(int(d) * w for d, w in zip(digits, range(first_weight, 1, -1), strict=True))
    rest = total % 11
    return 0 if rest < 2 else 11 - rest


def is_valid_cpf(value: str) -> bool:
    digits = re.sub(r"\D", "", str(value))
    if len(digits) != 11:
        return False
    if digits == digits[0] * 11:  # 111.111.111-11 passes the math but is invalid
        return False
    first = cpf_check_digit(digits[:9])
    second = cpf_check_digit(digits[:9] + str(first))
    return digits[9:] == f"{first}{second}"


def is_valid_email(value: str) -> bool:
    return bool(EMAIL_PATTERN.match(str(value)))


def is_valid_cep(value: str) -> bool:
    return bool(CEP_PATTERN.match(str(value)))


def is_valid_phone(value: str) -> bool:
    """Brazilian phone with area code: 10 digits (landline) or 11 (mobile)."""
    digits = re.sub(r"\D", "", str(value))
    return len(digits) in (10, 11)


def is_past_date(value: str) -> bool:
    """Expects an ISO date (the cleaner converts dd/mm/yyyy). Must not be in the future."""
    try:
        return date.fromisoformat(str(value)) <= date.today()
    except ValueError:
        return False


def is_number(value) -> bool:
    return isinstance(value, (int, float))


# Name used in the rules file -> (function, message shown in the report).
VALIDATORS = {
    "cpf": (is_valid_cpf, "invalid CPF"),
    "email": (is_valid_email, "invalid e-mail"),
    "cep": (is_valid_cep, "invalid CEP"),
    "phone": (is_valid_phone, "invalid phone"),
    "past_date": (is_past_date, "invalid or future date"),
    "number": (is_number, "not a number"),
}


def validate(df: pd.DataFrame, rules: dict) -> list[dict]:
    """Check every row and return a list of errors like
    {"row": 7, "column": "cpf", "rule": "cpf", "message": "invalid CPF", "value": "..."}.
    """
    errors = []
    required = rules.get("required_columns", [])
    validators = rules.get("validators", {})

    missing_columns = [c for c in required if c not in df.columns]
    if missing_columns:
        raise ValueError(f"Required columns not found in file: {missing_columns}")

    for _, row in df.iterrows():
        row_number = row["source_row"]
        for column in required:
            if row[column] == "":
                errors.append(_error(row_number, column, "required", "missing value", ""))

        for column, validator_name in validators.items():
            if column not in df.columns or row[column] == "":
                continue  # empty values are handled by the "required" rule
            if validator_name not in VALIDATORS:
                raise ValueError(f"Unknown validator '{validator_name}' for '{column}'")
            function, message = VALIDATORS[validator_name]
            if not function(row[column]):
                errors.append(_error(row_number, column, validator_name, message, row[column]))
    return errors


def _error(row: int, column: str, rule: str, message: str, value) -> dict:
    return {
        "row": int(row),
        "column": column,
        "rule": rule,
        "message": message,
        "value": str(value),
    }
