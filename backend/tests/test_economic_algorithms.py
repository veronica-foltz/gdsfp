import pytest

from app.algorithms.data_alignment import (
    find_latest_common_year,
    align_indicators_by_year
)

from app.algorithms.economic_metrics import (
    calculate_nominal_gdp_growth
)


def test_latest_common_year():

    indicators = {
        "gdp": [
            {"year": 2024, "value": 100},
            {"year": 2023, "value": 95}
        ],
        "debt": [
            {"year": 2023, "value": 120}
        ]
    }

    assert find_latest_common_year(indicators) == 2023


def test_no_common_year():

    indicators = {
        "gdp": [{"year": 2024, "value": 100}],
        "debt": [{"year": 2023, "value": 120}]
    }

    assert find_latest_common_year(indicators) is None


def test_empty_indicators():

    assert find_latest_common_year({}) is None


def test_align_indicators():

    indicators = {
        "gdp": [{"year": 2023, "value": 100}],
        "debt": [{"year": 2023, "value": 120}]
    }

    result = align_indicators_by_year(indicators, 2023)

    assert result == {
        "gdp": 100,
        "debt": 120
    }


def test_missing_indicator_year():

    indicators = {
        "gdp": [{"year": 2024, "value": 100}]
    }

    result = align_indicators_by_year(indicators, 2023)

    assert result["gdp"] is None


def test_nominal_gdp_growth():

    result = calculate_nominal_gdp_growth(0.025, 0.03)

    assert result == pytest.approx(0.05575)


def test_invalid_real_growth():

    with pytest.raises(ValueError):
        calculate_nominal_gdp_growth(-1, 0.03)


def test_invalid_deflator():

    with pytest.raises(ValueError):
        calculate_nominal_gdp_growth(0.025, -1)