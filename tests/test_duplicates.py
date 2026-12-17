import pandas as pd

from csv_cleaner.duplicates import find_duplicates


def make_df():
    return pd.DataFrame(
        {
            "source_row": [2, 3, 4, 5],
            "cpf": ["52998224725", "11144477735", "52998224725", ""],
            "email": ["ana@example.com", "bia@example.com", "carla@example.com", "bia@example.com"],
        }
    )


def test_duplicate_cpf_points_to_first_row():
    errors = find_duplicates(make_df(), ["cpf"])
    assert len(errors) == 1
    assert errors[0]["row"] == 4
    assert "first seen in row 2" in errors[0]["message"]


def test_duplicate_email_is_found_and_empty_values_are_ignored():
    errors = find_duplicates(make_df(), ["cpf", "email"])
    rows = sorted((e["column"], e["row"]) for e in errors)
    assert rows == [("cpf", 4), ("email", 5)]
