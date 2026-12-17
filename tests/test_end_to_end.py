import json

import pandas as pd

from csv_cleaner.cli import main
from csv_cleaner.config import load_rules
from csv_cleaner.pipeline import run


def test_full_run_on_sample_csv(sample_csv, tmp_path):
    result = run(sample_csv, tmp_path, load_rules())
    summary = result["summary"]

    assert summary["encoding"] == "latin-1"
    assert summary["separator"] == ";"
    assert summary["total_rows"] == 60
    assert summary["empty_rows_removed"] == 2
    assert summary["clean_rows"] == 46
    assert summary["rejected_rows"] == 12
    assert summary["errors_by_rule"]["duplicate"] == 2
    assert summary["duplicate_rows"] == 2
    assert (tmp_path / "cleaned.csv").exists()

    rejected = pd.read_csv(tmp_path / "rejected.csv", dtype=str)
    assert "reasons" in rejected.columns
    assert rejected["reasons"].str.contains("invalid CPF").any()

    saved = json.loads((tmp_path / "summary.json").read_text(encoding="utf-8"))
    assert saved["clean_rows"] == 46
    assert "<h1>csv-cleaner report</h1>" in (tmp_path / "report.html").read_text(encoding="utf-8")


def test_xlsx_gives_same_result_as_csv(sample_xlsx, tmp_path):
    summary = run(sample_xlsx, tmp_path, load_rules())["summary"]
    assert summary["clean_rows"] == 46
    assert summary["rejected_rows"] == 12


def test_cli_returns_error_for_unsupported_file(tmp_path, capsys):
    bad_file = tmp_path / "customers.txt"
    bad_file.write_text("x", encoding="utf-8")
    assert main([str(bad_file), "-o", str(tmp_path)]) == 1
    assert "Unsupported file type" in capsys.readouterr().err
