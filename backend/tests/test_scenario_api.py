from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_scenario_comparison():

    response = client.post(
        "/scenarios/compare",
        json={
            "initial_debt": 1.25,
            "start_year": 2026,
            "years": 30,
            "scenarios": {
                "baseline": {
                    "interest_rate": 0.05,
                    "gdp_growth": 0.03,
                    "primary_balance": -0.04
                }
            }
        }
    )

    assert response.status_code == 200
    assert "baseline" in response.json()
    assert len(
        response.json()["baseline"]["projections"]
    ) == 31


def test_empty_scenarios():

    response = client.post(
        "/scenarios/compare",
        json={
            "initial_debt": 1.25,
            "start_year": 2026,
            "years": 30,
            "scenarios": {}
        }
    )

    assert response.status_code == 422


def test_policy_comparison():

    response = client.post(
        "/scenarios/policy",
        json={
            "initial_debt": 1.25,
            "interest_rate": 0.05,
            "gdp_growth": 0.03,
            "primary_balance": -0.04,
            "start_year": 2026,
            "years": 30,
            "primary_balance_change": 0.02
        }
    )

    assert response.status_code == 200
    assert response.json()["debt_reduction"] > 0


def test_invalid_policy_adjustment():

    response = client.post(
        "/scenarios/policy",
        json={
            "initial_debt": 1.25,
            "interest_rate": 0.05,
            "gdp_growth": 0.03,
            "primary_balance": -0.04,
            "start_year": 2026,
            "years": 30,
            "interest_rate_change": -0.10
        }
    )

    assert response.status_code == 422