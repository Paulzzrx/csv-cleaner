"""Load the rules file (YAML) that says how each column is cleaned and validated."""

from pathlib import Path

import yaml

# Used when no rules file is given. Mirrors rules.yaml in the repository root.
DEFAULT_RULES = {
    "required_columns": ["name", "cpf", "email"],
    "cleaners": {
        "name": "name",
        "email": "lower",
        "cpf": "digits",
        "phone": "phone",
        "cep": "cep",
        "birth_date": "date",
        "credit_limit": "number",
    },
    "validators": {
        "cpf": "cpf",
        "email": "email",
        "phone": "phone",
        "cep": "cep",
        "birth_date": "past_date",
        "credit_limit": "number",
    },
    "duplicate_keys": ["cpf", "email"],
}

ALLOWED_KEYS = set(DEFAULT_RULES)


def load_rules(path: str | Path | None = None) -> dict:
    """Return the rules dict. Keys missing from the file fall back to the defaults."""
    rules = {key: value for key, value in DEFAULT_RULES.items()}
    if path is None:
        return rules

    with open(path, encoding="utf-8") as file:
        loaded = yaml.safe_load(file) or {}

    unknown = set(loaded) - ALLOWED_KEYS
    if unknown:
        raise ValueError(f"Unknown keys in rules file: {sorted(unknown)}")

    rules.update(loaded)
    return rules
