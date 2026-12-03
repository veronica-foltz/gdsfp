import numpy as np
import pytest

from app.algorithms.monte_carlo import simulate_debt

from app.algorithms.risk_metrics import (
    calculate_risk_metrics
)

from app.algorithms.debt_dynamics import forecast_debt


def test_simulation_dimensions():

    results = simulate_debt(
        1.25, 0.05, 0.01,
        0.03, 0.02,
        -0.04, 0.015,
        years=30,
        simulations=1000,
        seed=42
    )

    assert results.shape == (1000, 31)


def test_initial_debt():

    results = simulate_debt(
        1.25, 0.05, 0.01,
        0.03, 0.02,
        -0.04, 0.015,
        years=30,
        simulations=1000,
        seed=42
    )

    assert np.all(results[:, 0] == 1.25)


def test_reproducible_simulations():

    assumptions = {
        "initial_debt": 1.25,
        "interest_rate_mean": 0.05,
        "interest_rate_std": 0.01,
        "gdp_growth_mean": 0.03,
        "gdp_growth_std": 0.02,
        "primary_balance_mean": -0.04,
        "primary_balance_std": 0.015,
        "years": 30,
        "simulations": 1000,
        "seed": 42
    }

    first = simulate_debt(**assumptions)
    second = simulate_debt(**assumptions)

    assert np.array_equal(first, second)


def test_zero_uncertainty():

    results = simulate_debt(
        1.25, 0.05, 0,
        0.03, 0,
        -0.04, 0,
        years=30,
        simulations=100,
        seed=42
    )

    deterministic = forecast_debt(
        1.25, 0.05, 0.03, -0.04, 2026, 30
    )

    expected = np.array([
        item["debt_to_gdp"]
        for item in deterministic
    ])

    assert np.allclose(results, expected)


def test_invalid_simulation_count():

    with pytest.raises(ValueError):
        simulate_debt(
            1.25, 0.05, 0.01,
            0.03, 0.02,
            -0.04, 0.015,
            years=30,
            simulations=0
        )


def test_risk_probabilities():

    debt_paths = np.array([
        [1.25, 1.80, 2.10],
        [1.25, 2.10, 1.90],
        [1.25, 1.50, 1.70],
        [1.25, 2.20, 2.50]
    ])

    result = calculate_risk_metrics(
        debt_paths, 2026, 2.0
    )

    assert result["final_threshold_probability"] == 0.50
    assert result["crossing_probability"] == 0.75


def test_annual_projections():

    debt_paths = np.array([
        [1.25, 1.50, 1.75],
        [1.25, 1.60, 1.85]
    ])

    result = calculate_risk_metrics(
        debt_paths, 2026
    )

    assert len(result["annual_projections"]) == 3

    assert result["annual_projections"][0]["year"] == 2026

    assert result["annual_projections"][-1]["year"] == 2028


def test_percentile_order():

    debt_paths = np.array([
        [1.25, 1.50],
        [1.25, 2.00],
        [1.25, 2.50]
    ])

    result = calculate_risk_metrics(
        debt_paths, 2026
    )

    assert (
        result["final_p5"]
        <= result["final_median"]
        <= result["final_p95"]
    )


def test_invalid_threshold():

    debt_paths = np.array([
        [1.25, 1.50]
    ])

    with pytest.raises(ValueError):
        calculate_risk_metrics(
            debt_paths, 2026, 0
        )

def test_correlated_simulation():

    results = simulate_debt(
        1.25, 0.05, 0.01,
        0.03, 0.02,
        -0.04, 0.015,
        years=30,
        simulations=1000,
        seed=42,
        correlation_matrix=[
            [1.0, -0.3, -0.2],
            [-0.3, 1.0, 0.6],
            [-0.2, 0.6, 1.0]
        ]
    )

    assert results.shape == (1000, 31)
    assert np.all(np.isfinite(results))


def test_correlated_reproducibility():

    assumptions = {
        "initial_debt": 1.25,
        "interest_rate_mean": 0.05,
        "interest_rate_std": 0.01,
        "gdp_growth_mean": 0.03,
        "gdp_growth_std": 0.02,
        "primary_balance_mean": -0.04,
        "primary_balance_std": 0.015,
        "years": 30,
        "simulations": 1000,
        "seed": 42,
        "correlation_matrix": [
            [1.0, -0.3, -0.2],
            [-0.3, 1.0, 0.6],
            [-0.2, 0.6, 1.0]
        ]
    }

    first = simulate_debt(**assumptions)
    second = simulate_debt(**assumptions)

    assert np.array_equal(first, second)


def test_correlated_zero_uncertainty():

    results = simulate_debt(
        1.25, 0.05, 0,
        0.03, 0,
        -0.04, 0,
        years=30,
        simulations=100,
        seed=42,
        correlation_matrix=[
            [1.0, -0.3, -0.2],
            [-0.3, 1.0, 0.6],
            [-0.2, 0.6, 1.0]
        ]
    )

    deterministic = forecast_debt(
        1.25, 0.05, 0.03, -0.04, 2026, 30
    )

    expected = np.array([
        item["debt_to_gdp"]
        for item in deterministic
    ])

    assert np.allclose(results, expected)


def test_invalid_simulation_correlation():

    with pytest.raises(ValueError):
        simulate_debt(
            1.25, 0.05, 0.01,
            0.03, 0.02,
            -0.04, 0.015,
            years=30,
            simulations=1000,
            correlation_matrix=[
                [1.0, 2.0, 0.0],
                [2.0, 1.0, 0.0],
                [0.0, 0.0, 1.0]
            ]
        )