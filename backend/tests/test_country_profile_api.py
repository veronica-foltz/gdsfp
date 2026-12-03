from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


MOCK_PROFILE = {
    "country_code": "USA",
    "year": 2024,
    "gdp": 29_000_000_000_000,
    "real_gdp_growth": 0.025,
    "gdp_deflator": 0.03,
    "nominal_gdp_growth": 0.05575,
    "debt_to_gdp": 1.25,
    "revenue_to_gdp": 0.18,
    "population": 340_000_000,
    "source": "World Bank"
}


@patch("app.routers.country_profile.build_country_profile")
def test_country_profile(mock_profile):

    mock_profile.return_value = MOCK_PROFILE

    response = client.get("/countries/USA/profile")

    assert response.status_code == 200
    assert response.json()["country_code"] == "USA"
    assert response.json()["debt_to_gdp"] == 1.25


@patch("app.routers.country_profile.build_country_profile")
def test_country_forecast(mock_profile):

    mock_profile.return_value = MOCK_PROFILE

    response = client.post(
        "/countries/USA/forecast",
        json={
            "interest_rate": 0.05,
            "primary_balance": -0.04,
            "years": 30,
            "stress_threshold": 2.0
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["projections"]) == 31
    assert data["projections"][0]["year"] == 2024
    assert data["projections"][-1]["year"] == 2054


@patch("app.routers.country_profile.build_country_profile")
def test_unavailable_country_data(mock_profile):

    mock_profile.side_effect = ValueError(
        "No common reporting year available"
    )

    response = client.get("/countries/USA/profile")

    assert response.status_code == 422