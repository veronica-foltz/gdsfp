import pytest

from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


valid_payload = {
    "total_debt": 38,
    "gdp": 30.4,
    "government_revenue": 5,
    "interest_rate": 0.05,
    "gdp_growth": 0.03,
    "primary_balance": -0.04
}


def test_fiscal_analysis_success():
    response = client.post(
        "/fiscal/analyze",
        json=valid_payload
    )

    assert response.status_code == 200

    data = response.json()

    assert data["debt_to_gdp"] == pytest.approx(1.25)
    assert data["interest_payments"] == pytest.approx(1.9)
    assert data["interest_burden"] == pytest.approx(0.38)
    assert data["stabilizing_balance"] == pytest.approx(
        0.02427184466
    )
    assert data["fiscal_adjustment_required"] == pytest.approx(
        0.06427184466
    )
    assert data["projected_next_year_debt_to_gdp"] == pytest.approx(
        1.31427184466
    )


def test_invalid_gdp():
    payload = {**valid_payload, "gdp": 0}

    response = client.post(
        "/fiscal/analyze",
        json=payload
    )

    assert response.status_code == 422


def test_invalid_revenue():
    payload = {**valid_payload, "government_revenue": 0}

    response = client.post(
        "/fiscal/analyze",
        json=payload
    )

    assert response.status_code == 422


def test_invalid_growth():
    payload = {**valid_payload, "gdp_growth": -1}

    response = client.post(
        "/fiscal/analyze",
        json=payload
    )

    assert response.status_code == 422


def test_missing_required_field():
    payload = valid_payload.copy()
    del payload["total_debt"]

    response = client.post(
        "/fiscal/analyze",
        json=payload
    )

    assert response.status_code == 422