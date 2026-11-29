import pytest

from app.algorithms.debt_dynamics import calculate_next_year_debt


def test_debt_increases():
    result = calculate_next_year_debt(
        1.25, 0.05, 0.03, -0.04
    )

    assert result == pytest.approx(1.31427184466)


def test_debt_decreases():
    result = calculate_next_year_debt(
        1.00, 0.02, 0.05, 0.02
    )

    assert result < 1.00

def test_debt_remains_stable():
    result = calculate_next_year_debt(
        1.00, 0.03, 0.03, 0.00
    )

    assert result == pytest.approx(1.00)


def test_invalid_gdp_growth():
    with pytest.raises(ValueError):
        calculate_next_year_debt(
            1.00, 0.03, -1.00, 0.00
        )


def test_zero_debt():
    result = calculate_next_year_debt(
        0.00, 0.03, 0.03, 0.00
    )

    assert result == pytest.approx(0.00)