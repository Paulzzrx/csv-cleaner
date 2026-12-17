import pytest

from csv_cleaner.config import DEFAULT_RULES, load_rules


def test_rules_file_overrides_only_given_keys(tmp_path):
    rules_file = tmp_path / "rules.yaml"
    rules_file.write_text("required_columns: [cpf]\n", encoding="utf-8")
    rules = load_rules(rules_file)
    assert rules["required_columns"] == ["cpf"]
    assert rules["validators"] == DEFAULT_RULES["validators"]


def test_unknown_key_in_rules_file_is_an_error(tmp_path):
    rules_file = tmp_path / "rules.yaml"
    rules_file.write_text("requird_columns: [cpf]\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Unknown keys"):
        load_rules(rules_file)
