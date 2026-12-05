import pytest

from app.algorithms.country_forecasting import (
    compare_country_forecasts
)

from app.algorithms.comparative_risk import (
    calculate_comparative_metrics,
    rank_countries
)


PROFILES = {
    "USA": {
        "year": 2026,
        "debt_to_gdp": 1.25,
        "nominal_gdp_growth": 0.03
    },
    "JPN": {
        "year": 2026,
        "debt_to_gdp": 2.40,
        "nominal_gdp_growth": 0.025
    },
    "DEU": {
        "year": 2026,
        "debt_to_gdp": 0.65,
        "nominal_gdp_growth": 0.03
    }
}


ASSUMPTIONS = {
    "USA": {
        "interest_rate": 0.05,
        "primary_balance": -0.04
    },
    "JPN": {
        "interest_rate": 0.01,
        "primary_balance": -0.01
    },
    "DEU": {
        "interest_rate": 0.025,
        "primary_balance": 0.0
    }
}


@pytest.fixture
def forecasts():

    result = compare_country_forecasts(
        profiles=PROFILES,
        assumptions=ASSUMPTIONS,
        years=30
    )

    return result["forecasts"]


def test_multi_country_forecast(forecasts):

    assert len(forecasts) == 3

    assert len(
        forecasts["USA"]["projections"]
    ) == 31


def test_missing_country_assumptions():

    result = compare_country_forecasts(
        profiles=PROFILES,
        assumptions={
            "USA": ASSUMPTIONS["USA"]
        },
        years=30
    )

    assert result["successful_countries"] == 1
    assert result["failed_countries"] == 2


def test_empty_country_profiles():

    with pytest.raises(ValueError):

        compare_country_forecasts(
            profiles={},
            assumptions=ASSUMPTIONS,
            years=30
        )


def test_invalid_forecast_years():

    with pytest.raises(ValueError):

        compare_country_forecasts(
            profiles=PROFILES,
            assumptions=ASSUMPTIONS,
            years=0
        )


def test_comparative_debt_change(forecasts):

    metrics = calculate_comparative_metrics(
        forecasts["USA"]
    )

    assert metrics["debt_change"] == pytest.approx(
        3.8337298423837756 - 1.25
    )

    assert metrics["debt_direction"] == "increasing"


def test_interest_growth_differential(forecasts):

    metrics = calculate_comparative_metrics(
        forecasts["USA"]
    )

    assert metrics[
        "interest_growth_differential"
    ] == pytest.approx(0.02)


def test_fiscal_adjustment_ranking(forecasts):

    rankings = rank_countries(
        forecasts,
        metric="fiscal_adjustment_required"
    )

    assert rankings[0]["country_code"] == "USA"
    assert rankings[0]["rank"] == 1


def test_threshold_ranking(forecasts):

    rankings = rank_countries(
        forecasts,
        metric="years_to_threshold",
        descending=False
    )

    assert rankings[0]["country_code"] == "JPN"
    assert rankings[0]["years_to_threshold"] == 0

    assert rankings[-1]["country_code"] == "DEU"
    assert rankings[-1]["rank"] is None


def test_invalid_ranking_metric(forecasts):

    with pytest.raises(ValueError):

        rank_countries(
            forecasts,
            metric="invalid_metric"
        )