import numpy as np
import pytest

from app.algorithms.sensitivity_analysis import (
    calculate_sensitivity
)

from app.algorithms.economic_sampling import (
    sample_economic_variable
)


def test_sensitivity_analysis():

    result = calculate_sensitivity(
        1.25, 0.05, 0.03, -0.04, 2026, 30
    )

    assert result["interest_rate"]["difference"] > 0
    assert result["gdp_growth"]["difference"] < 0
    assert result["primary_balance"]["difference"] < 0


def test_invalid_sensitivity_change():

    with pytest.raises(ValueError):
        calculate_sensitivity(
            1.25, 0.05, 0.03, -0.04, 2026, 30,
            change=0
        )


def test_sample_size():

    samples = sample_economic_variable(
        0.03, 0.02, 10000, seed=42
    )

    assert samples.shape == (10000,)


def test_sample_statistics():

    samples = sample_economic_variable(
        0.03, 0.02, 10000, seed=42
    )

    assert np.mean(samples) == pytest.approx(
        0.03, abs=0.001
    )

    assert np.std(samples) == pytest.approx(
        0.02, abs=0.001
    )


def test_reproducible_sampling():

    first = sample_economic_variable(
        0.03, 0.02, 1000, seed=42
    )

    second = sample_economic_variable(
        0.03, 0.02, 1000, seed=42
    )

    assert np.array_equal(first, second)


def test_invalid_standard_deviation():

    with pytest.raises(ValueError):
        sample_economic_variable(
            0.03, -0.02, 1000
        )