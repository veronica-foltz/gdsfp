import pytest

from app.utils.validators import (
    validate_country_code
)


def test_valid_country_code():

    assert validate_country_code("USA") == "USA"


def test_lowercase_country_code():

    assert validate_country_code("usa") == "USA"


def test_country_code_whitespace():

    assert validate_country_code(" JPN ") == "JPN"


def test_invalid_country_code_length():

    with pytest.raises(ValueError):

        validate_country_code("US")


def test_invalid_country_code_characters():

    with pytest.raises(ValueError):

        validate_country_code("123")