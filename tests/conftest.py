from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def sample_csv() -> Path:
    return PROJECT_ROOT / "samples" / "customers.csv"


@pytest.fixture
def sample_xlsx() -> Path:
    return PROJECT_ROOT / "samples" / "customers.xlsx"
