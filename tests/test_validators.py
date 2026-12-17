import pytest

from csv_cleaner.validators import (
    cpf_check_digit,
    is_number,
    is_past_date,
    is_valid_cep,
    is_valid_cpf,
    is_valid_email,
    is_valid_phone,
)


def test_cpf_check_digits_follow_the_algorithm():
    # 529.982.247-25 is the classic example used in tutorials (not a real person).
    assert cpf_check_digit("529982247") == 2
    assert cpf_check_digit("5299822472") == 5


@pytest.mark.parametrize("cpf", ["529.982.247-25", "52998224725"])
def test_valid_cpf_with_or_without_punctuation(cpf):
    assert is_valid_cpf(cpf)


@pytest.mark.parametrize("cpf", ["529.982.247-26", "52998224752", "123", "abc"])
def test_cpf_with_wrong_digits_or_size_is_invalid(cpf):
    assert not is_valid_cpf(cpf)


def test_cpf_with_all_digits_equal_is_invalid():
    assert not is_valid_cpf("111.111.111-11")


@pytest.mark.parametrize("email", ["ana@example.com", "joao.silva+promo@mail.test"])
def test_valid_emails(email):
    assert is_valid_email(email)


@pytest.mark.parametrize("email", ["ana@", "ana.example.com", "ana @example.com", "ana@mail"])
def test_invalid_emails(email):
    assert not is_valid_email(email)


def test_cep_format():
    assert is_valid_cep("01310-100")
    assert is_valid_cep("01310100")
    assert not is_valid_cep("1234-56")


def test_phone_needs_area_code():
    assert is_valid_phone("11987654321")
    assert is_valid_phone("1133334444")
    assert not is_valid_phone("987654321")


def test_date_must_not_be_in_the_future():
    assert is_past_date("1990-12-25")
    assert not is_past_date("2099-01-01")
    assert not is_past_date("31/02/1990")


def test_is_number():
    assert is_number(1234.56)
    assert not is_number("abc")
