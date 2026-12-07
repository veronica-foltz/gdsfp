from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app

from app.core.config import settings


client = TestClient(app)


def test_liveness_endpoint():

    response = client.get("/system/live")

    assert response.status_code == 200

    assert response.json()["status"] == "healthy"


def test_readiness_endpoint():

    response = client.get("/system/ready")

    assert response.status_code == 200

    assert response.json()["status"] == "ready"


@patch(
    "app.routers.system.check_readiness"
)
def test_readiness_failure(mock):

    mock.return_value = {
        "status": "not_ready",
        "checks": {
            "configuration": True,
            "cache": False
        }
    }

    response = client.get("/system/ready")

    assert response.status_code == 503


def test_diagnostics_endpoint():

    with patch.object(
        settings,
        "environment",
        "development"
    ):

        response = client.get(
            "/system/diagnostics"
        )

    assert response.status_code == 200

    data = response.json()

    assert "uptime_seconds" in data
    assert "configuration" in data
    assert "cache" in data


def test_production_diagnostics_disabled():

    with patch.object(
        settings,
        "environment",
        "production"
    ):

        response = client.get(
            "/system/diagnostics"
        )

    assert response.status_code == 404