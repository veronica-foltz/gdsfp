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
    "app.services.country_comparison.build_comparison_profile",
    return_value=MOCK_PROFILE
)
def test_country_profile_retrieval(mock):

    result = get_country_profiles(["USA"])

    assert result["requested_countries"] == 1
    assert result["successful_countries"] == 1
    assert result["failed_countries"] == 0


@patch(
    "app.services.country_comparison.build_comparison_profile",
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
    "app.services.country_comparison.build_comparison_profile"
)
def test_partial_country_failure(mock):

    def retrieve(code):
        if code == "JPN":
            raise ValueError("Missing economic data")
        return MOCK_PROFILE

    mock.side_effect = retrieve

    result = get_country_profiles(
        ["USA", "JPN"]
    )

    assert result["successful_countries"] == 1
    assert result["failed_countries"] == 1
    assert "JPN" in result["errors"]


@patch(
    "app.services.country_comparison.build_comparison_profile",
    side_effect=httpx.TimeoutException("Timeout")
)
def test_country_api_timeout(mock):

    result = get_country_profiles(["USA"])

    assert result["failed_countries"] == 1

    assert result["errors"]["USA"] == (
        "World Bank API timed out"
    )


def test_comparison_requires_only_forecast_inputs():
    from app.services.country_comparison import build_comparison_profile, COMPARISON_INDICATORS

    observations = {
        "debt_to_gdp": [{"year": 2022, "value": 120}],
        "real_gdp_growth": [{"year": 2023, "value": 3}, {"year": 2022, "value": 2}],
        "gdp_deflator": [{"year": 2022, "value": 4}],
    }
    with patch("app.services.country_comparison.fetch_indicators_concurrently", return_value=observations) as fetch:
        profile = build_comparison_profile("USA")

    assert set(COMPARISON_INDICATORS) == set(observations)
    assert fetch.call_args.kwargs["indicators"] == COMPARISON_INDICATORS
    assert profile["year"] == 2022
    assert profile["debt_to_gdp"] == pytest.approx(1.2)
    assert profile["nominal_gdp_growth"] == pytest.approx(0.0608)


def test_incompatible_reporting_years_not_mixed():
    from app.services.country_comparison import build_comparison_profile

    observations = {
        "debt_to_gdp": [{"year": 2021, "value": 120}],
        "real_gdp_growth": [{"year": 2022, "value": 2}],
        "gdp_deflator": [{"year": 2022, "value": 4}],
    }
    with patch("app.services.country_comparison.fetch_indicators_concurrently", return_value=observations):
        with pytest.raises(ValueError, match="No common reporting year"):
            build_comparison_profile("USA")


def test_country_profiles_fetch_in_parallel():
    from threading import Barrier

    barrier = Barrier(3, timeout=5)

    def retrieve(code):
        barrier.wait()
        return {**MOCK_PROFILE, "country_code": code}

    with patch("app.services.country_comparison.build_comparison_profile", side_effect=retrieve):
        result = get_country_profiles(["USA", "JPN", "DEU"])

    assert list(result["profiles"]) == ["USA", "JPN", "DEU"]
    assert result["successful_countries"] == 3
