from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


MONTE_CARLO_PAYLOAD = {
    "initial_debt": 1.25,
    "interest_rate_mean": 0.05,
    "interest_rate_std": 0.01,
    "gdp_growth_mean": 0.03,
    "gdp_growth_std": 0.02,
    "primary_balance_mean": -0.04,
    "primary_balance_std": 0.015,
    "start_year": 2026,
    "years": 30,
    "simulations": 1000,
    "stress_threshold": 2.0,
    "seed": 42
}


SENSITIVITY_PAYLOAD = {
    "initial_debt": 1.25,
    "interest_rate": 0.05,
    "gdp_growth": 0.03,
    "primary_balance": -0.04,
    "start_year": 2026,
    "years": 30,
    "change": 0.01
}


def test_monte_carlo_endpoint():

    response = client.post(
        "/quantitative/monte-carlo",
        json=MONTE_CARLO_PAYLOAD
    )

    assert response.status_code == 200

    data = response.json()

    assert data["simulations"] == 1000
    assert len(data["annual_projections"]) == 31
    assert 0 <= data["crossing_probability"] <= 1


def test_correlated_monte_carlo_endpoint():

    payload = {
        **MONTE_CARLO_PAYLOAD,
        "correlation_matrix": [
            [1.0, -0.3, -0.2],
            [-0.3, 1.0, 0.6],
            [-0.2, 0.6, 1.0]
        ]
    }

    response = client.post(
        "/quantitative/monte-carlo",
        json=payload
    )

    assert response.status_code == 200


def test_invalid_correlation_endpoint():

    payload = {
        **MONTE_CARLO_PAYLOAD,
        "correlation_matrix": [
            [1.0, 2.0, 0.0],
            [2.0, 1.0, 0.0],
            [0.0, 0.0, 1.0]
        ]
    }

    response = client.post(
        "/quantitative/monte-carlo",
        json=payload
    )

    assert response.status_code == 422


def test_invalid_simulation_count():

    payload = {
        **MONTE_CARLO_PAYLOAD,
        "simulations": 100000
    }

    response = client.post(
        "/quantitative/monte-carlo",
        json=payload
    )

    assert response.status_code == 422


def test_sensitivity_endpoint():

    response = client.post(
        "/quantitative/sensitivity",
        json=SENSITIVITY_PAYLOAD
    )

    assert response.status_code == 200

    results = response.json()["results"]

    assert results["interest_rate"]["difference"] > 0
    assert results["gdp_growth"]["difference"] < 0
    assert results["primary_balance"]["difference"] < 0


def test_invalid_sensitivity_change():

    payload = {
        **SENSITIVITY_PAYLOAD,
        "change": 0
    }

    response = client.post(
        "/quantitative/sensitivity",
        json=payload
    )

    assert response.status_code == 422