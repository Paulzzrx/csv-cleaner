import pandas as pd
import pytest

from csv_cleaner.cleaners import (
    apply_cleaners,
    drop_empty_rows,
    normalize_cep,
    normalize_name,
    normalize_phone,
    parse_br_number,
    parse_date,
    strip_whitespace,
)


def test_strip_whitespace_trims_and_collapses_spaces():
    df = pd.DataFrame({"name": ["  Ana   Souza "], "city": ["Santos "]})
    result = strip_whitespace(df)
    assert result.loc[0, "name"] == "Ana Souza"
    assert result.loc[0, "city"] == "Santos"


def test_drop_empty_rows_counts_removed_rows():
    df = pd.DataFrame({"source_row": [2, 3, 4], "name": ["Ana", "", "Bia"], "cpf": ["1", "", ""]})
    result, removed = drop_empty_rows(df)
    assert removed == 1
    assert list(result["source_row"]) == [2, 4]


def test_normalize_name_keeps_portuguese_particles_lowercase():
    assert normalize_name("MARIA DA conceição") == "Maria da Conceição"
    assert normalize_name("pedro henrique dos santos") == "Pedro Henrique dos Santos"


def test_normalize_phone_removes_symbols_and_country_code():
    assert normalize_phone("(11) 98765-4321") == "11987654321"
    assert normalize_phone("+55 11 98765-4321") == "11987654321"


def test_normalize_cep_adds_dash():
    assert normalize_cep("01310100") == "01310-100"
    assert normalize_cep("123") == "123"


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("25/12/1990", "1990-12-25"), ("1990-12-25", "1990-12-25"), ("31/02/1990", "31/02/1990")],
)
def test_parse_date(raw, expected):
    assert parse_date(raw) == expected


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("1.234,56", 1234.56),
        ("R$ 12.500,00", 12500.0),
        ("800,5", 800.5),
        ("1234.56", 1234.56),
        ("1.000", 1000.0),
        ("abc", "abc"),
    ],
)
def test_parse_br_number(raw, expected):
    assert parse_br_number(raw) == expected


def test_apply_cleaners_uses_rules_and_skips_unknown_columns():
    df = pd.DataFrame({"email": ["Ana@Example.COM"], "cpf": ["529.982.247-25"]})
    result = apply_cleaners(df, {"email": "lower", "cpf": "digits", "missing": "digits"})
    assert result.loc[0, "email"] == "ana@example.com"
    assert result.loc[0, "cpf"] == "52998224725"
