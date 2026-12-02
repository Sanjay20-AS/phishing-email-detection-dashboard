from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import app


client = TestClient(app)


def test_health_check_returns_healthy_status() -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "healthy"
    assert payload["application"] == "Phishing Email Detection Dashboard"
    assert payload["version"] == "0.2.0"
    assert payload["environment"] == "development"
    assert "timestamp" in payload
    assert "database" not in payload
    assert "ml_engine" not in payload


def test_health_check_handles_internal_failure(monkeypatch) -> None:
    def failing_health(_settings: Settings):
        raise RuntimeError("Simulated health service failure")

    monkeypatch.setattr("app.api.v1.health.get_application_health", failing_health)

    response = client.get("/api/v1/health")

    assert response.status_code == 503
    assert response.json() == {"detail": "Application health check failed."}


def test_cors_headers_for_local_frontend_origin() -> None:
    origin = "http://localhost:5173"
    response = client.get("/api/v1/health", headers={"Origin": origin})

    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == origin


def test_cors_preflight_options_request() -> None:
    origin = "http://localhost:5173"
    response = client.options(
        "/api/v1/health",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == origin


def test_openapi_documentation_available() -> None:
    docs_response = client.get("/docs")
    schema_response = client.get("/openapi.json")

    assert docs_response.status_code == 200
    assert schema_response.status_code == 200
    schema = schema_response.json()
    assert "/api/v1/health" in schema["paths"]


def test_settings_cors_origin_parsing() -> None:
    csv_settings = Settings(cors_origins="http://localhost:5173, http://127.0.0.1:5173")
    json_settings = Settings(cors_origins='["http://localhost:5173", "http://127.0.0.1:5173"]')

    assert csv_settings.cors_origin_list == [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]
    assert json_settings.cors_origin_list == [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]
