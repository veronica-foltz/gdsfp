import pytest
import httpx

from unittest.mock import patch

from app.services.concurrent_data import (
    fetch_indicators_concurrently
)


INDICATORS = {
    "gdp": "NY.GDP.MKTP.CD",
    "population": "SP.POP.TOTL"
}


def mock_indicator(country_code, indicator):

    if indicator == "NY.GDP.MKTP.CD":

        return [
            {"year": 2024, "value": 28000000000000}
        ]

    if indicator == "SP.POP.TOTL":

        return [
            {"year": 2024, "value": 340000000}
        ]

    return []


@patch(
    "app.services.concurrent_data.get_indicator",
    side_effect=mock_indicator
)
def test_concurrent_retrieval(mock):

    result = fetch_indicators_concurrently(
        country_code="USA",
        indicators=INDICATORS
    )

    assert "gdp" in result
    assert "population" in result
    assert mock.call_count == 2


@patch(
    "app.services.concurrent_data.get_indicator",
    side_effect=mock_indicator
)
def test_concurrent_result_order(mock):

    result = fetch_indicators_concurrently(
        country_code="USA",
        indicators=INDICATORS
    )

    assert list(result.keys()) == [
        "gdp",
        "population"
    ]


@patch(
    "app.services.concurrent_data.get_indicator",
    side_effect=mock_indicator
)
def test_country_code_normalization(mock):

    fetch_indicators_concurrently(
        country_code=" usa ",
        indicators=INDICATORS
    )

    for call in mock.call_args_list:

        assert call.args[0] == "USA"


def test_empty_indicators():

    with pytest.raises(ValueError):

        fetch_indicators_concurrently(
            country_code="USA",
            indicators={}
        )


def test_invalid_worker_count():

    with pytest.raises(ValueError):

        fetch_indicators_concurrently(
            country_code="USA",
            indicators=INDICATORS,
            max_workers=0
        )


@patch(
    "app.services.concurrent_data.get_indicator",
    side_effect=httpx.ConnectError(
        "Connection failed"
    )
)
def test_concurrent_network_failure(mock):

    with pytest.raises(httpx.ConnectError):

        fetch_indicators_concurrently(
            country_code="USA",
            indicators=INDICATORS
        )