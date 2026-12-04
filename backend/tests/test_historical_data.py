import pytest
import numpy as np

from unittest.mock import patch

from app.services.historical_data import (
    get_historical_data
)

from app.algorithms.historical_preprocessing import (
    prepare_historical_data
)


HISTORICAL_DATA = {
    "real_gdp_growth": [
        {"year": 2020, "value": 2.0},
        {"year": 2021, "value": 3.0},
        {"year": 2022, "value": 4.0}
    ],
    "gdp_deflator": [
        {"year": 2020, "value": 2.0},
        {"year": 2021, "value": 2.5},
        {"year": 2022, "value": 3.0}
    ],
    "debt_to_gdp": [
        {"year": 2020, "value": 120.0},
        {"year": 2022, "value": 125.0}
    ]
}


def test_historical_data_filtering():

    records = [
        {"year": 2024, "value": 3.0},
        {"year": 2022, "value": 2.0},
        {"year": 2019, "value": 1.0}
    ]

    with patch(
        "app.services.historical_data.get_indicator",
        return_value=records
    ):

        result = get_historical_data(
            "USA", 2020, 2024
        )

    years = [
        record["year"]
        for record in result["real_gdp_growth"]
    ]

    assert years == [2022, 2024]


def test_invalid_historical_date_range():

    with pytest.raises(ValueError):

        get_historical_data(
            "USA", 2024, 2000
        )


def test_historical_preprocessing():

    df = prepare_historical_data(
        HISTORICAL_DATA
    )

    assert len(df) == 3

    assert "nominal_gdp_growth" in df.columns


def test_percentage_conversion():

    df = prepare_historical_data(
        HISTORICAL_DATA
    )

    assert df.loc[
        2020, "real_gdp_growth"
    ] == pytest.approx(0.02)


def test_nominal_gdp_growth():

    df = prepare_historical_data(
        HISTORICAL_DATA
    )

    assert df.loc[
        2020, "nominal_gdp_growth"
    ] == pytest.approx(0.0404)


def test_optional_missing_data():

    df = prepare_historical_data(
        HISTORICAL_DATA
    )

    assert np.isnan(
        df.loc[2021, "debt_to_gdp"]
    )

    assert len(df) == 3


def test_missing_required_indicator():

    with pytest.raises(ValueError):

        prepare_historical_data({
            "real_gdp_growth": [
                {"year": 2020, "value": 2.0}
            ]
        })


def test_empty_historical_data():

    with pytest.raises(ValueError):

        prepare_historical_data({})