# csv-cleaner

[![CI](https://github.com/Paulzzrx/csv-cleaner/actions/workflows/ci.yml/badge.svg)](https://github.com/Paulzzrx/csv-cleaner/actions/workflows/ci.yml)

A command-line tool that **cleans and validates customer spreadsheets** (CSV or Excel `.xlsx`)
and tells you exactly which rows are wrong and why.

It is built for the kind of file that usually arrives from a Brazilian ERP or an Excel export:
`;` separator, `latin-1` encoding, CPFs with and without punctuation, dates as `dd/mm/yyyy`,
money as `1.234,56`, extra spaces, names in ALL CAPS and the odd duplicated customer.

## What it does

1. **Reads** `.csv` or `.xlsx` with pandas. For CSV it detects the separator (`;` or `,`) and
   the encoding (`utf-8` or `latin-1`) automatically. Headers are normalized
   (`Birth Date` → `birth_date`).
2. **Cleans** every value:
   - trims and collapses spaces, removes fully empty rows
   - names: `MARIA DA conceição` → `Maria da Conceição`
   - e-mail to lower case, CPF to digits only, phone to digits (`+55 (11) 98765-4321` → `11987654321`)
   - CEP: `01310100` → `01310-100`
   - dates: `25/12/1990` or `1990-12-25` → `1990-12-25`
   - Brazilian numbers: `R$ 1.234,56` → `1234.56`
3. **Validates** each row: required fields, CPF check digits, e-mail format, CEP format,
   phone length, date not in the future, numeric values.
4. **Finds duplicates** by CPF and by e-mail (compared after cleaning, so
   `123.456.789-09` and `12345678909` are the same customer).
5. **Writes a report** to the output folder:

| File | Content |
|------|---------|
| `cleaned.csv` | rows that passed every rule, already cleaned |
| `rejected.csv` | rows with at least one error, plus a `reasons` column |
| `summary.json` | counts per rule/column and the full error list |
| `report.html` | the same information as a simple page you can open in the browser |

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"

python -m csv_cleaner samples/customers.csv --output out/
# or, using the installed console script:
csv-cleaner samples/customers.xlsx --rules rules.yaml --output out/xlsx
```

Options:

```
csv-cleaner INPUT [-r RULES] [-o OUTPUT]

  INPUT              path to a .csv or .xlsx file
  -r, --rules        YAML rules file (default: built-in rules, same as rules.yaml)
  -o, --output       folder where results are written (default: out)
```

The command exits with code `1` and a short message for unsupported files, missing required
columns or an invalid rules file.

### Example output

Real output of `python -m csv_cleaner samples/customers.csv --output out/`:

```
Input:              customers.csv (csv, latin-1, sep ';')
Rows read:          60
Empty rows removed: 2
Clean rows:         46
Rejected rows:      12
Duplicate rows:     2

Errors by rule:
  cpf          3
  email        2
  required     2
  past_date    2
  duplicate    2
  cep          1
  phone        1
  number       1

Files written:
  out\cleaned.csv
  out\rejected.csv
  out\summary.json
  out\report.html
```

And the `reasons` column of `rejected.csv` (`source_row` is the line number in the original
file, so you can find it in Excel):

```
source_row             name                                          reasons
        50     Lucas Mendes                                 cpf: invalid CPF
        51   Fernanda Alves                                 cpf: invalid CPF
        52    Ricardo Nunes                            email: invalid e-mail
        53    Beatriz Moura                             email: missing value
        54     Gustavo Reis                                 cep: invalid CEP
        55    Camila Duarte               birth_date: invalid or future date
        56    Rodrigo Prado               birth_date: invalid or future date
        57   Patrícia Lopes phone: invalid phone; credit_limit: not a number
        58                                               name: missing value
        59 Mariana Teixeira         cpf: duplicate cpf (first seen in row 3)
        60  Leonardo Castro     email: duplicate email (first seen in row 2)
        61    Simone Barros          cpf: invalid CPF; email: invalid e-mail
```

## Validation rules

| Rule | Column(s) | A value is rejected when… | Message in `reasons` |
|------|-----------|---------------------------|----------------------|
| `required` | `name`, `cpf`, `email` | the cell is empty | `missing value` |
| `cpf` | `cpf` | not 11 digits, all digits equal, or wrong check digits | `invalid CPF` |
| `email` | `email` | does not match `user@domain.tld` | `invalid e-mail` |
| `phone` | `phone` | not 10 (landline) or 11 (mobile) digits with area code | `invalid phone` |
| `cep` | `cep` | not 8 digits (`01310-100` or `01310100`) | `invalid CEP` |
| `past_date` | `birth_date` | not a real date, or a date in the future | `invalid or future date` |
| `number` | `credit_limit` | could not be parsed as a number | `not a number` |
| `duplicate` | `cpf`, `email` | the value already appeared in an earlier row | `duplicate cpf (first seen in row N)` |

A row with at least one error goes to `rejected.csv`; all its reasons are joined with `; `.

## The rules file

`rules.yaml` decides which columns are required, how each column is cleaned and which validator
applies to it. Any key you leave out falls back to the built-in default, and a misspelled key is
reported as an error instead of being silently ignored.

```yaml
required_columns: [name, cpf, email]   # empty value -> row rejected

cleaners:            # applied BEFORE validation
  name: name         # available: name, lower, digits, phone, cep, date, number
  email: lower
  cpf: digits
  phone: phone
  cep: cep
  birth_date: date
  credit_limit: number

validators:          # empty cells are skipped here (required_columns handles them)
  cpf: cpf           # available: cpf, email, phone, cep, past_date, number
  email: email
  phone: phone
  cep: cep
  birth_date: past_date
  credit_limit: number

duplicate_keys: [cpf, email]
```

Columns that are not in the file are simply skipped, except for `required_columns`, which must
exist.

### How the CPF check works

A CPF has 9 base digits and 2 check digits. For each check digit, multiply the previous digits
by decreasing weights (10, 9, … 2 for the first; 11, 10, … 2 for the second), sum the results
and take the remainder of the division by 11. A remainder below 2 gives `0`, otherwise the
digit is `11 - remainder`. CPFs with all digits equal (`111.111.111-11`) pass the math but are
rejected. See `cpf_check_digit` in [`validators.py`](src/csv_cleaner/validators.py).

## Sample data

`samples/customers.csv` (latin-1, `;`) and `samples/customers.xlsx` contain 60 **fake**
customers generated by [`scripts/generate_samples.py`](scripts/generate_samples.py) with a fixed
random seed. CPFs are created by the check-digit algorithm from random numbers (or broken on
purpose), so they do not belong to real people. Some rows have problems the cleaner should fix
(spaces, caps, `+55` phones, ISO dates, `R$` values) and some have problems it should reject.

```bash
python scripts/generate_samples.py
```

## Running tests and lint

```bash
pytest          # 40 tests: validators, cleaners, duplicates, config and end-to-end runs
ruff check .
```

CI runs both on Python 3.12 and 3.13 ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)).

## Project structure

```
csv-cleaner/
├── src/csv_cleaner/
│   ├── __main__.py     # makes `python -m csv_cleaner` work
│   ├── cli.py          # argparse entry point, prints the summary
│   ├── pipeline.py     # one run: read -> clean -> validate -> duplicates -> write
│   ├── config.py       # default rules + loading rules.yaml
│   ├── reader.py       # CSV/XLSX loading, separator and encoding detection
│   ├── cleaners.py     # functions that fix values (names, phones, dates, numbers...)
│   ├── validators.py   # CPF, e-mail, CEP, phone, date and required checks
│   ├── duplicates.py   # duplicates by CPF / e-mail
│   └── report.py       # clean/rejected CSVs, summary.json and report.html
├── tests/              # pytest tests
├── samples/            # fake customers.csv and customers.xlsx
├── scripts/            # sample data generator
├── rules.yaml          # default rules, documented
└── pyproject.toml      # dependencies and the `csv-cleaner` console script
```

## Design choices

- **Cleaning never rejects, validation never changes data.** Cleaners return the value unchanged
  when they cannot fix it (for example `31/02/1990`), and the validator then reports it. This
  keeps each function small and easy to test.
- **Everything is read as text** (`dtype=str`), so pandas does not turn CPFs like `012...` into
  numbers and drop the leading zero.
- **Errors are plain dicts** (`row`, `column`, `rule`, `message`, `value`), which makes the JSON
  and HTML reports a simple loop.

## What I learned

- How Brazilian spreadsheets break naive parsers: `;` separators, latin-1, decimal commas, and
  why reading everything as a string first is safer.
- The CPF check-digit algorithm and why "looks valid" is not the same as "is valid".
- Keeping a data pipeline readable by separating reading, cleaning, validating and reporting.
- Writing parametrized pytest tests and an end-to-end test on a deterministic sample file.
- Setting up a small CI pipeline with a Python version matrix and a linter.

## Next steps

- Optional `--format xlsx` to write the cleaned file back to Excel.
- Validate CNPJ (company IDs) with the same check-digit idea.
- Let `rules.yaml` define custom columns with a regex validator.
- Process very large files in chunks (`pd.read_csv(..., chunksize=...)`).

## License

[MIT](LICENSE) © 2026 Paulo Santos
