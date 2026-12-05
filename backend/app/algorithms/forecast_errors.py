import numpy as np


def calculate_forecast_errors(
    actual: list,
    predicted: list
) -> dict:

    actual_values = np.asarray(
        actual,
        dtype=float
    )

    predicted_values = np.asarray(
        predicted,
        dtype=float
    )

    if (
        actual_values.ndim != 1
        or predicted_values.ndim != 1
    ):
        raise ValueError(
            "Forecast values must be one-dimensional"
        )

    if actual_values.size == 0:

        raise ValueError(
            "Forecast values cannot be empty"
        )

    if actual_values.shape != predicted_values.shape:

        raise ValueError(
            "Actual and predicted values must have equal lengths"
        )

    if (
        not np.all(np.isfinite(actual_values))
        or not np.all(np.isfinite(predicted_values))
    ):
        raise ValueError(
            "Forecast values must be finite"
        )

    errors = predicted_values - actual_values

    mae = np.mean(
        np.abs(errors)
    )

    mse = np.mean(
        np.square(errors)
    )

    rmse = np.sqrt(mse)

    bias = np.mean(errors)

    mape = None

    if np.all(actual_values != 0):

        mape = np.mean(
            np.abs(errors / actual_values)
        ) * 100

    return {
        "observations": int(actual_values.size),
        "mae": float(mae),
        "mse": float(mse),
        "rmse": float(rmse),
        "mape": float(mape) if mape is not None else None,
        "bias": float(bias),
        "maximum_absolute_error": float(
            np.max(np.abs(errors))
        )
    }