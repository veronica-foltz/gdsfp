import pytest
import pandas as pd
import numpy as np

from app.algorithms.historical_calibration import (
    estimate_parameters
)


DATA = pd.DataFrame(
    {
        "growth": [0.02, 0.04, 0.06],
        "interest": [0.03, 0.05, 0.07]
    },
    index=[2020, 2021, 2022]
)


def test_historical_mean():

    result = estimate_parameters(
        DATA,
        columns=["growth"],
        min_observations=3
    )

    assert result["parameters"]["growth"][
        "mean"
    ] == pytest.approx(0.04)


def test_sample_standard_deviation():

    result = estimate_parameters(
        DATA,
        columns=["growth"],
        min_observations=3
    )

    assert result["parameters"]["growth"][
        "std"
    ] == pytest.approx(0.02)


def test_historical_correlation():

    result = estimate_parameters(
        DATA,
        columns=["growth", "interest"],
        min_observations=3
    )

    assert np.allclose(
        result["correlation_matrix"],
        [[1, 1], [1, 1]]
    )


def test_historical_covariance():

    result = estimate_parameters(
        DATA,
        columns=["growth", "interest"],
        min_observations=3
    )

    assert np.allclose(
        result["covariance_matrix"],
        [
            [0.0004, 0.0004],
            [0.0004, 0.0004]
        ]
    )


def test_insufficient_observations():

    with pytest.raises(ValueError):

        estimate_parameters(
            DATA,
            columns=["growth"],
            min_observations=10
        )


def test_zero_variance_correlation():

    df = pd.DataFrame(
        {
            "growth": [0.02, 0.02, 0.02],
            "interest": [0.03, 0.05, 0.07]
        },
        index=[2020, 2021, 2022]
    )

    result = estimate_parameters(
        df,
        columns=["growth", "interest"],
        min_observations=3
    )

    assert result["correlation_matrix"] is None