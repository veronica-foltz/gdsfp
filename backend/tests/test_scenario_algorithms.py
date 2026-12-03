import pytest

from app.algorithms.scenario_analysis import (
    analyze_scenario,
    compare_scenarios
)

from app.algorithms.policy_analysis import compare_policy


def test_analyze_scenario():

    result = analyze_scenario(
        1.25, 0.05, 0.03, -0.04, 2026, 30
    )

    assert len(result["projections"]) == 31
    assert result["final_debt_to_gdp"] == pytest.approx(
        3.8337298423837756
    )
    assert result["threshold_year"] == 2037


def test_compare_scenarios():

    scenarios = {
        "optimistic": {
            "interest_rate": 0.03,
            "gdp_growth": 0.05,
            "primary_balance": -0.01
        },
        "pessimistic": {
            "interest_rate": 0.07,
            "gdp_growth": 0.01,
            "primary_balance": -0.06
        }
    }

    result = compare_scenarios(
        1.25, 2026, 30, scenarios
    )

    assert (
        result["optimistic"]["final_debt_to_gdp"]
        < result["pessimistic"]["final_debt_to_gdp"]
    )


def test_policy_reduces_debt():

    result = compare_policy(
        1.25, 0.05, 0.03, -0.04, 2026, 30,
        primary_balance_change=0.02
    )

    assert result["debt_reduction"] > 0


def test_no_policy_change():

    result = compare_policy(
        1.25, 0.05, 0.03, -0.04, 2026, 30
    )

    assert result["debt_reduction"] == pytest.approx(0)


def test_invalid_adjusted_interest_rate():

    with pytest.raises(ValueError):
        compare_policy(
            1.25, 0.05, 0.03, -0.04, 2026, 30,
            interest_rate_change=-0.10
        )


def test_invalid_adjusted_growth():

    with pytest.raises(ValueError):
        compare_policy(
            1.25, 0.05, 0.03, -0.04, 2026, 30,
            gdp_growth_change=-1.10
        )