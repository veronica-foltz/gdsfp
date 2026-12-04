import numpy as np
import pandas as pd


def prepare_historical_data(
    historical_data: dict
) -> pd.DataFrame:

    if not historical_data:
        raise ValueError(
            "Historical data cannot be empty"
        )

    series = {}

    for name, records in historical_data.items():

        year_values = {
            record["year"]: record["value"]
            for record in records
        }

        series[name] = pd.Series(
            year_values,
            dtype=float
        )

    df = pd.DataFrame(series)

    df.index.name = "year"

    df = df.sort_index()

    df = df.replace(
        [np.inf, -np.inf],
        np.nan
    )

    required_columns = [
        "real_gdp_growth",
        "gdp_deflator"
    ]

    if not all(
        column in df.columns
        for column in required_columns
    ):
        raise ValueError(
            "Required economic indicators are missing"
        )

    df = df.dropna(
        subset=required_columns
    ).copy()

    if df.empty:
        raise ValueError(
            "No aligned GDP observations available"
        )

    df = df / 100

    if (
        (df["real_gdp_growth"] <= -1).any()
        or (df["gdp_deflator"] <= -1).any()
    ):
        raise ValueError(
            "Invalid historical growth rates"
        )

    df["nominal_gdp_growth"] = (
        (1 + df["real_gdp_growth"])
        * (1 + df["gdp_deflator"])
        - 1
    )

    return df