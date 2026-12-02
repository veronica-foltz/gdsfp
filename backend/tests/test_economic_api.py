import httpx

from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


@patch("app.routers.economic.get_indicator")
def test_economic_data_success(mock_indicator):

    mock_indicator.return_value = [
        {"year": 2024, "value": 29000000000000}
    ]

    response = client.get("/economic/USA/gdp")

    assert response.status_code == 200
    assert response.json()["country_code"] == "USA"
    assert response.json()["source"] == "World Bank"

    mock_indicator.assert_called_once_with(
        "USA", "NY.GDP.MKTP.CD"
    )


def test_unsupported_indicator():

    response = client.get("/economic/USA/invalid")

    assert response.status_code == 400


@patch("app.routers.economic.get_indicator")
def test_missing_data(mock_indicator):

    mock_indicator.return_value = []

    response = client.get("/economic/USA/gdp")

    assert response.status_code == 404


@patch("app.routers.economic.get_indicator")
def test_external_api_failure(mock_indicator):

    mock_indicator.side_effect = httpx.ConnectError(
        "Connection failed"
    )

    response = client.get("/economic/USA/gdp")

    assert response.status_code == 502


@patch("app.routers.economic.get_indicator")
def test_external_api_timeout(mock_indicator):

    mock_indicator.side_effect = httpx.ReadTimeout(
        "Request timed out"
    )

    response = client.get("/economic/USA/gdp")

    assert response.status_code == 504