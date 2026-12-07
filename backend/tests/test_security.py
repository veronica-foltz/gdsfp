from fastapi.testclient import TestClient

from app.main import app

from app.core.config import settings


client = TestClient(app)


def test_security_headers():

    response = client.get("/health")

    assert response.status_code == 200

    assert response.headers[
        "x-content-type-options"
    ] == "nosniff"

    assert response.headers[
        "x-frame-options"
    ] == "DENY"

    assert "referrer-policy" in response.headers

    assert "permissions-policy" in response.headers


def test_allowed_cors_origin():

    origin = settings.allowed_origins[0]

    response = client.get(
        "/health",
        headers={"Origin": origin}
    )

    assert response.headers[
        "access-control-allow-origin"
    ] == origin


def test_disallowed_cors_origin():

    response = client.get(
        "/health",
        headers={
            "Origin": "https://unauthorized-example.com"
        }
    )

    assert (
        "access-control-allow-origin"
        not in response.headers
    )


def test_cors_preflight():

    response = client.options(
        "/forecast/",
        headers={
            "Origin": settings.allowed_origins[0],
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type"
        }
    )

    assert response.status_code == 200


def test_oversized_request():

    response = client.post(
        "/forecast/",
        content=b"{}",
        headers={
            "Content-Type": "application/json",
            "Content-Length": str(
                settings.max_request_size + 1
            )
        }
    )

    assert response.status_code == 413