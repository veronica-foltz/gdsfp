import pytest

from app.algorithms.forecast_errors import (
    calculate_forecast_errors
)


def test_mean_absolute_error():

    result = calculate_forecast_errors(
        [1.0, 1.1, 1.2],
        [1.05, 1.0, 1.3]
    )

    assert result["mae"] == pytest.approx(
        0.0833333333
    )


def test_root_mean_squared_error():

    result = calculate_forecast_errors(
        [1.0, 1.1, 1.2],
        [1.05, 1.0, 1.3]
    )

    assert result["rmse"] == pytest.approx(
        0.0866025404
    )


def test_perfect_forecast():

    result = calculate_forecast_errors(
        [1.0, 1.1, 1.2],
        [1.0, 1.1, 1.2]
    )

    assert result["mae"] == 0
    assert result["mse"] == 0
    assert result["rmse"] == 0
    assert result["mape"] == 0
    assert result["bias"] == 0


def test_forecast_bias():

    result = calculate_forecast_errors(
        [1.0, 1.1],
        [1.1, 1.2]
    )

    assert result["bias"] == pytest.approx(0.1)


def test_unequal_array_lengths():

    with pytest.raises(ValueError):

        calculate_forecast_errors(
            [1.0, 1.1],
            [1.0]
        )


def test_empty_forecast_values():

    with pytest.raises(ValueError):

        calculate_forecast_errors([], [])


def test_non_finite_values():

    with pytest.raises(ValueError):

        calculate_forecast_errors(
            [1.0, float("nan")],
            [1.0, 1.1]
        )


def test_zero_actual_value():

    result = calculate_forecast_errors(
        [0.0, 1.0],
        [0.1, 1.1]
    )

    assert result["mape"] is None

    assert result["mae"] == pytest.approx(0.1)