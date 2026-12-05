import pytest
import httpx

from unittest.mock import patch

from app.services.country_comparison import (
    get_country_profiles
)


MOCK_PROFILE = {
    "country_code": "USA",
    "year": 2024,
    "debt_to_gdp": 1.25,
    "nominal_gdp_growth": 0.03
}


@patch(
    "app.services.country_comparison.build_country_profile",
    return_value=MOCK_PROFILE
)
def test_country_profile_retrieval(mock):

    result = get_country_profiles(["USA"])

    assert result["requested_countries"] == 1
    assert result["successful_countries"] == 1
    assert result["failed_countries"] == 0


@patch(
    "app.services.country_comparison.build_country_profile",
    return_value=MOCK_PROFILE
)
def test_duplicate_country_removal(mock):

    result = get_country_profiles(
        ["USA", "usa", " USA "]
    )

    assert result["requested_countries"] == 1
    assert mock.call_count == 1


def test_empty_country_list():

    with pytest.raises(ValueError):

        get_country_profiles([])


def test_country_limit():

    with pytest.raises(ValueError):

        get_country_profiles(
            [f"C{i}" for i in range(11)]
        )


@patch(
    "app.services.country_comparison.build_country_profile"
)
def test_partial_country_failure(mock):

    mock.side_effect = [
        MOCK_PROFILE,
        ValueError("Missing economic data")
    ]

    result = get_country_profiles(
        ["USA", "JPN"]
    )

    assert result["successful_countries"] == 1
    assert result["failed_countries"] == 1
    assert "JPN" in result["errors"]


@patch(
    "app.services.country_comparison.build_country_profile",
    side_effect=httpx.TimeoutException("Timeout")
)
def test_country_api_timeout(mock):

    result = get_country_profiles(["USA"])

    assert result["failed_countries"] == 1

    assert result["errors"]["USA"] == (
        "World Bank API timed out"
    )