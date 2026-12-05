from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


MOCK_PROFILES = {
    "requested_countries": 2,
    "successful_countries": 2,
    "failed_countries": 0,
    "profiles": {
        "USA": {
            "year": 2026,
            "debt_to_gdp": 1.25,
            "nominal_gdp_growth": 0.03
        },
        "JPN": {
            "year": 2026,
            "debt_to_gdp": 2.40,
            "nominal_gdp_growth": 0.025
        }
    },
    "errors": {}
}


PAYLOAD = {
    "countries": {
        "USA": {
            "interest_rate": 0.05,
            "primary_balance": -0.04
        },
        "JPN": {
            "interest_rate": 0.01,
            "primary_balance": -0.01
        }
    },
    "years": 30,
    "stress_threshold": 2.0,
    "ranking_metric": "fiscal_adjustment_required",
    "descending": True
}


@patch(
    "app.routers.comparison.get_country_profiles",
    return_value=MOCK_PROFILES
)
def test_comparison_endpoint(mock):

    response = client.post(
        "/comparison/countries",
        json=PAYLOAD
    )

    assert response.status_code == 200

    data = response.json()

    assert data["requested_countries"] == 2
    assert data["successful_countries"] == 2
    assert len(data["rankings"]) == 2
    assert len(data["forecasts"]) == 2


def test_invalid_ranking_metric():

    payload = {
        **PAYLOAD,
        "ranking_metric": "invalid"
    }

    response = client.post(
        "/comparison/countries",
        json=payload
    )

    assert response.status_code == 422


def test_empty_countries():

    payload = {
        **PAYLOAD,
        "countries": {}
    }

    response = client.post(
        "/comparison/countries",
        json=payload
    )

    assert response.status_code == 422


def test_duplicate_country_codes():

    payload = {
        **PAYLOAD,
        "countries": {
            "USA": {
                "interest_rate": 0.05,
                "primary_balance": -0.04
            },
            "usa": {
                "interest_rate": 0.05,
                "primary_balance": -0.04
            }
        }
    }

    response = client.post(
        "/comparison/countries",
        json=payload
    )

    assert response.status_code == 422


@patch(
    "app.routers.comparison.get_country_profiles"
)
def test_partial_comparison_failure(mock):

    mock.return_value = {
        "requested_countries": 2,
        "successful_countries": 1,
        "failed_countries": 1,
        "profiles": {
            "USA": MOCK_PROFILES["profiles"]["USA"]
        },
        "errors": {
            "JPN": "Missing economic data"
        }
    }

    response = client.post(
        "/comparison/countries",
        json=PAYLOAD
    )

    assert response.status_code == 200

    data = response.json()

    assert data["successful_countries"] == 1
    assert data["failed_countries"] == 1
    assert "JPN" in data["errors"]
    assert len(data["rankings"]) == 1