"""Write the output files: clean rows, rejected rows, JSON summary and HTML report."""

import html
import json
from collections import Counter
from pathlib import Path

import pandas as pd


def split_rows(df: pd.DataFrame, errors: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Rows with no errors go to 'clean'. The others go to 'rejected' with a 'reasons' column."""
    reasons: dict[int, list[str]] = {}
    for error in errors:
        reasons.setdefault(error["row"], []).append(f"{error['column']}: {error['message']}")

    has_error = df["source_row"].isin(reasons.keys())
    clean = df[~has_error].copy()
    rejected = df[has_error].copy()
    rejected["reasons"] = rejected["source_row"].map(lambda row: "; ".join(reasons[row]))
    return clean, rejected


def build_summary(
    info: dict,
    total_rows: int,
    empty_removed: int,
    clean: pd.DataFrame,
    rejected: pd.DataFrame,
    errors: list[dict],
) -> dict:
    by_rule = Counter(error["rule"] for error in errors)
    by_column = Counter(error["column"] for error in errors)
    duplicate_rows = {error["row"] for error in errors if error["rule"] == "duplicate"}
    return {
        "input_file": info["input_file"],
        "format": info["format"],
        "encoding": info["encoding"],
        "separator": info["separator"],
        "total_rows": total_rows,
        "empty_rows_removed": empty_removed,
        "clean_rows": len(clean),
        "rejected_rows": len(rejected),
        "duplicate_rows": len(duplicate_rows),
        "total_errors": len(errors),
        "errors_by_rule": dict(by_rule.most_common()),
        "errors_by_column": dict(by_column.most_common()),
    }


def write_outputs(
    output_dir: str | Path,
    clean: pd.DataFrame,
    rejected: pd.DataFrame,
    summary: dict,
    errors: list[dict],
) -> dict[str, Path]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "clean": output_dir / "cleaned.csv",
        "rejected": output_dir / "rejected.csv",
        "summary": output_dir / "summary.json",
        "report": output_dir / "report.html",
    }
    # utf-8-sig adds a BOM so Excel opens accents correctly.
    clean.to_csv(paths["clean"], index=False, encoding="utf-8-sig")
    rejected.to_csv(paths["rejected"], index=False, encoding="utf-8-sig")

    full_summary = {**summary, "errors": errors}
    summary_json = json.dumps(full_summary, indent=2, ensure_ascii=False)
    paths["summary"].write_text(summary_json, encoding="utf-8")
    paths["report"].write_text(render_html(summary, errors), encoding="utf-8")
    return paths


def render_html(summary: dict, errors: list[dict]) -> str:
    def esc(value) -> str:
        return html.escape(str(value))

    counts = "".join(
        f"<tr><td>{esc(rule)}</td><td>{count}</td></tr>"
        for rule, count in summary["errors_by_rule"].items()
    )
    error_rows = "".join(
        f"<tr><td>{e['row']}</td><td>{esc(e['column'])}</td><td>{esc(e['rule'])}</td>"
        f"<td>{esc(e['message'])}</td><td>{esc(e['value'])}</td></tr>"
        for e in sorted(errors, key=lambda e: e["row"])
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>csv-cleaner report</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 2rem; color: #222; }}
  table {{ border-collapse: collapse; margin-bottom: 2rem; }}
  th, td {{ border: 1px solid #ccc; padding: 4px 10px; text-align: left; }}
  th {{ background: #f0f0f0; }}
  .cards span {{ display: inline-block; margin-right: 1.5rem; font-size: 1.1rem; }}
</style>
</head>
<body>
<h1>csv-cleaner report</h1>
<p>Input: <code>{esc(summary["input_file"])}</code></p>
<div class="cards">
  <span>Total rows: <b>{summary["total_rows"]}</b></span>
  <span>Empty rows removed: <b>{summary["empty_rows_removed"]}</b></span>
  <span>Clean: <b>{summary["clean_rows"]}</b></span>
  <span>Rejected: <b>{summary["rejected_rows"]}</b></span>
  <span>Duplicates: <b>{summary["duplicate_rows"]}</b></span>
</div>
<h2>Errors by rule</h2>
<table><tr><th>Rule</th><th>Count</th></tr>{counts}</table>
<h2>All errors</h2>
<table><tr><th>Row</th><th>Column</th><th>Rule</th><th>Message</th><th>Value</th></tr>{error_rows}</table>
</body>
</html>
"""
