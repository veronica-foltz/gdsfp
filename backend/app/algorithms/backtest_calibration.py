import pandas as pd

from app.algorithms.historical_calibration import (
    estimate_parameters
)


def calibrate_backtest_assumptions(
    historical_df: pd.DataFrame,
    forecast_start_year: int,
    min_observations: int = 10
) -> dict:

    calibration_data = historical_df.loc[
        historical_df.index < forecast_start_year
    ].copy()

    if calibration_data.empty:

        raise ValueError(
            "No historical calibration data available"
        )

    calibration = estimate_parameters(
        df=calibration_data,
        columns=["nominal_gdp_growth"],
        min_observations=min_observations
    )

    return calibration