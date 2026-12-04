from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


MOCK_DATA = {
    "real_gdp_growth": [
        {
            "year": year,
            "value": 2.0 + (year % 3)
        }
        for year in range(2000, 2025)
    ],
    "gdp_deflator": [
        {
            "year": year,
            "value": 2.0
        }
        for year in range(2000, 2025)
    ]
}


CALIBRATION_PAYLOAD = {
    "start_year": 2000,
    "end_year": 2024,
    "min_observations": 10
}


SIMULATION_PAYLOAD = {
    **CALIBRATION_PAYLOAD,
    "initial_debt": 1.25,
    "interest_rate_mean": 0.05,
    "interest_rate_std": 0.01,
    "primary_balance_mean": -0.04,
    "primary_balance_std": 0.015,
    "forecast_start_year": 2026,
    "years": 30,
    "simulations": 1000,
    "stress_threshold": 2.0,
    "seed": 42
}


@patch(
    "app.routers.historical.get_historical_data",
    return_value=MOCK_DATA
)
def test_historical_calibration_endpoint(mock):

    response = client.post(
        "/historical/USA/calibrate",
        json=CALIBRATION_PAYLOAD
    )

    assert response.status_code == 200

    data = response.json()

    assert data["country_code"] == "USA"

    assert data["observations"] == 25

    assert "nominal_gdp_growth" in data["parameters"]


@patch(
    "app.routers.historical.get_historical_data",
    return_value=MOCK_DATA
)
def test_historical_simulation_endpoint(mock):

    response = client.post(
        "/historical/USA/simulate",
        json=SIMULATION_PAYLOAD
    )

    assert response.status_code == 200

    data = response.json()

    assert "calibration" in data

    assert "risk" in data

    assert data["risk"]["simulations"] == 1000

    assert len(
        data["risk"]["annual_projections"]
    ) == 31


@patch(
    "app.routers.historical.get_historical_data",
    return_value=MOCK_DATA
)
def test_insufficient_historical_data(mock):

    payload = {
        **CALIBRATION_PAYLOAD,
        "min_observations": 100
    }

    response = client.post(
        "/historical/USA/calibrate",
        json=payload
    )

    assert response.status_code == 422


def test_invalid_simulation_count():

    payload = {
        **SIMULATION_PAYLOAD,
        "simulations": 100000
    }

    response = client.post(
        "/historical/USA/simulate",
        json=payload
    )

    assert response.status_code == 422


def test_future_calibration_data():

    payload = {
        **SIMULATION_PAYLOAD,
        "forecast_start_year": 2020
    }

    response = client.post(
        "/historical/USA/simulate",
        json=payload
    )

    assert response.status_code == 422