import pytest
import httpx

from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


MOCK_HISTORICAL_DATA = {
    "real_gdp_growth": [
        {"year": year, "value": 2.0}
        for year in range(2000, 2025)
    ],
    "gdp_deflator": [
        {"year": year, "value": 2.0}
        for year in range(2000, 2025)
    ],
    "debt_to_gdp": [
        {
            "year": year,
            "value": 100 + (year - 2000) * 2
        }
        for year in range(2000, 2025)
    ],
    "revenue_to_gdp": [
        {"year": year, "value": 18.0}
        for year in range(2000, 2025)
    ]
}


PAYLOAD = {
    "calibration_start_year": 2000,
    "start_year": 2015,
    "end_year": 2024,
    "interest_rate": 0.04,
    "primary_balance": -0.03,
    "min_observations": 10
}


@patch(
    "app.routers.backtesting.get_historical_data",
    return_value=MOCK_HISTORICAL_DATA
)
def test_backtesting_endpoint(mock):

    response = client.post(
        "/backtesting/USA",
        json=PAYLOAD
    )

    assert response.status_code == 200

    data = response.json()

    assert data["country_code"] == "USA"

    assert data["calibration"]["observations"] == 15

    assert data["calibration"]["end_year"] == 2014

    assert data["backtest"]["evaluated_years"] == 9

    assert "skill_score" in data["performance"]

    assert data["backtest"]["assumptions"][
        "gdp_growth"
    ] == pytest.approx(0.0404)


def test_invalid_backtest_period():

    payload = {
        **PAYLOAD,
        "start_year": 2024,
        "end_year": 2015
    }

    response = client.post(
        "/backtesting/USA",
        json=payload
    )

    assert response.status_code == 422


def test_invalid_calibration_period():

    payload = {
        **PAYLOAD,
        "calibration_start_year": 2020
    }

    response = client.post(
        "/backtesting/USA",
        json=payload
    )

    assert response.status_code == 422


@patch(
    "app.routers.backtesting.get_historical_data",
    return_value=MOCK_HISTORICAL_DATA
)
def test_insufficient_calibration_observations(mock):

    payload = {
        **PAYLOAD,
        "min_observations": 30
    }

    response = client.post(
        "/backtesting/USA",
        json=payload
    )

    assert response.status_code == 422


@patch(
    "app.routers.backtesting.get_historical_data",
    side_effect=httpx.TimeoutException("Timeout")
)
def test_backtesting_timeout(mock):

    response = client.post(
        "/backtesting/USA",
        json=PAYLOAD
    )

    assert response.status_code == 504


@patch(
    "app.routers.backtesting.get_historical_data",
    side_effect=httpx.ConnectError("Connection failed")
)
def test_backtesting_connection_error(mock):

    response = client.post(
        "/backtesting/USA",
        json=PAYLOAD
    )

    assert response.status_code == 502