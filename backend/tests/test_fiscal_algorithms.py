import pytest

from app.algorithms.fiscal_stress import find_threshold_year

from app.algorithms.debt_servicing import (
    calculate_interest_payments,
    calculate_interest_burden
)

from app.algorithms.debt_stabilization import (
    calculate_stabilizing_balance
)

from app.algorithms.debt_dynamics import (
    calculate_next_year_debt
)


def test_threshold_reached():
    projections = [
        {"year": 2026, "debt_to_gdp": 1.25},
        {"year": 2027, "debt_to_gdp": 1.50},
        {"year": 2028, "debt_to_gdp": 2.00}
    ]

    assert find_threshold_year(projections, 2.0) == 2028


def test_threshold_not_reached():
    projections = [
        {"year": 2026, "debt_to_gdp": 1.25}
    ]

    assert find_threshold_year(projections, 2.0) is None


def test_invalid_threshold():
    with pytest.raises(ValueError):
        find_threshold_year([], 0)


def test_interest_payments():
    assert calculate_interest_payments(
        38, 0.04
    ) == pytest.approx(1.52)


def test_interest_burden():
    assert calculate_interest_burden(
        38, 0.04, 5
    ) == pytest.approx(0.304)


def test_invalid_revenue():
    with pytest.raises(ValueError):
        calculate_interest_burden(38, 0.04, 0)


def test_stabilizing_balance():
    result = calculate_stabilizing_balance(
        1.25, 0.05, 0.03
    )

    assert result == pytest.approx(0.02427184466)


def test_stabilization_accuracy():
    balance = calculate_stabilizing_balance(
        1.25, 0.05, 0.03
    )

    result = calculate_next_year_debt(
        1.25, 0.05, 0.03, balance
    )

    assert result == pytest.approx(1.25)