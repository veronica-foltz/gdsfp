import pytest
import pandas as pd

from app.algorithms.backtesting import (
    backtest_debt_forecast
)

from app.algorithms.model_evaluation import (
    evaluate_model_performance
)

from app.algorithms.backtest_calibration import (
    calibrate_backtest_assumptions
)


HISTORICAL_DEBT = [
    {"year": 2020, "debt_to_gdp": 1.00},
    {"year": 2021, "debt_to_gdp": 1.04},
    {"year": 2022, "debt_to_gdp": 1.08},
    {"year": 2023, "debt_to_gdp": 1.12},
    {"year": 2024, "debt_to_gdp": 1.16},
    {"year": 2025, "debt_to_gdp": 1.20}
]


@pytest.fixture
def backtest():

    return backtest_debt_forecast(
        historical_debt=HISTORICAL_DEBT,
        interest_rate=0.04,
        gdp_growth=0.04,
        primary_balance=-0.03,
        start_year=2020,
        end_year=2025
    )


def test_historical_backtest(backtest):

    assert backtest["evaluated_years"] == 5

    assert backtest["missing_years"] == 0

    assert backtest["metrics"]["mae"] == (
        pytest.approx(0.03)
    )


def test_initial_year_excluded(backtest):

    assert backtest["comparisons"][0]["year"] == 2021


def test_missing_historical_observation():

    incomplete_data = [
        record
        for record in HISTORICAL_DEBT
        if record["year"] != 2022
    ]

    result = backtest_debt_forecast(
        historical_debt=incomplete_data,
        interest_rate=0.04,
        gdp_growth=0.04,
        primary_balance=-0.03,
        start_year=2020,
        end_year=2025
    )

    assert result["evaluated_years"] == 4

    assert result["missing_years"] == 1


def test_missing_initial_year():

    with pytest.raises(ValueError):

        backtest_debt_forecast(
            historical_debt=HISTORICAL_DEBT,
            interest_rate=0.04,
            gdp_growth=0.04,
            primary_balance=-0.03,
            start_year=2019,
            end_year=2025
        )


def test_invalid_backtest_period():

    with pytest.raises(ValueError):

        backtest_debt_forecast(
            historical_debt=HISTORICAL_DEBT,
            interest_rate=0.04,
            gdp_growth=0.04,
            primary_balance=-0.03,
            start_year=2025,
            end_year=2020
        )


def test_duplicate_historical_year():

    duplicate_data = (
        HISTORICAL_DEBT + [HISTORICAL_DEBT[0]]
    )

    with pytest.raises(ValueError):

        backtest_debt_forecast(
            historical_debt=duplicate_data,
            interest_rate=0.04,
            gdp_growth=0.04,
            primary_balance=-0.03,
            start_year=2020,
            end_year=2025
        )


def test_benchmark_outperformance(backtest):

    result = evaluate_model_performance(
        backtest
    )

    assert result["outperforms_benchmark"] is True

    assert result["skill_score"] == pytest.approx(
        0.75
    )


def test_benchmark_underperformance():

    backtest = backtest_debt_forecast(
        historical_debt=HISTORICAL_DEBT,
        interest_rate=0.04,
        gdp_growth=0.04,
        primary_balance=-0.10,
        start_year=2020,
        end_year=2025
    )

    result = evaluate_model_performance(
        backtest
    )

    assert result["outperforms_benchmark"] is False

    assert result["skill_score"] == pytest.approx(
        -0.5
    )


def test_zero_benchmark_error():

    backtest = {
        "initial_debt_to_gdp": 1.0,
        "comparisons": [
            {
                "year": 2021,
                "actual": 1.0,
                "predicted": 1.0
            }
        ]
    }

    result = evaluate_model_performance(
        backtest
    )

    assert result["skill_score"] is None

    assert result["outperforms_benchmark"] is False


def test_calibration_excludes_future_data():

    df = pd.DataFrame(
        {
            "nominal_gdp_growth": (
                [0.04] * 10 + [0.20] * 5
            )
        },
        index=range(2010, 2025)
    )

    result = calibrate_backtest_assumptions(
        historical_df=df,
        forecast_start_year=2020,
        min_observations=10
    )

    assert result["observations"] == 10

    assert result["end_year"] == 2019

    assert result["parameters"][
        "nominal_gdp_growth"
    ]["mean"] == pytest.approx(0.04)


def test_insufficient_calibration_data():

    df = pd.DataFrame(
        {"nominal_gdp_growth": [0.04] * 5},
        index=range(2010, 2015)
    )

    with pytest.raises(ValueError):

        calibrate_backtest_assumptions(
            historical_df=df,
            forecast_start_year=2020,
            min_observations=10
        )