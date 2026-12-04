import numpy as np
import pandas as pd


def estimate_parameters(
    df: pd.DataFrame,
    columns: list,
    min_observations: int = 10
) -> dict:

    if not columns:
        raise ValueError(
            "At least one economic variable is required"
        )

    if min_observations < 2:
        raise ValueError(
            "At least two observations are required"
        )

    if not all(
        column in df.columns
        for column in columns
    ):
        raise ValueError(
            "Required economic variables are missing"
        )

    observations = df[columns].replace(
        [np.inf, -np.inf],
        np.nan
    ).dropna()

    observations = observations.sort_index()

    count = len(observations)

    if count < min_observations:
        raise ValueError(
            f"Insufficient historical observations: "
            f"{count} available, "
            f"{min_observations} required"
        )

    means = observations.mean()

    standard_deviations = observations.std(
        ddof=1
    )

    parameters = {}

    for column in columns:

        parameters[column] = {
            "mean": float(means[column]),
            "std": float(
                standard_deviations[column]
            )
        }

    correlation_matrix = None

    if (
        len(columns) > 1
        and (standard_deviations > 0).all()
    ):

        correlation_matrix = (
            observations.corr()
            .to_numpy()
            .tolist()
        )

    covariance_matrix = (
        observations.cov()
        .to_numpy()
        .tolist()
    )

    return {
        "observations": count,
        "start_year": int(
            observations.index.min()
        ),
        "end_year": int(
            observations.index.max()
        ),
        "variables": columns,
        "parameters": parameters,
        "correlation_matrix": correlation_matrix,
        "covariance_matrix": covariance_matrix
    }