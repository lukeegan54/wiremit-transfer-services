from dataclasses import replace

from fastapi.testclient import TestClient

from app.main import create_app


def test_health_ok_when_database_is_reachable(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_reports_error_when_database_is_unreachable(fresh_db):
    broken = replace(fresh_db, port=1)  # nothing listens on port 1
    with TestClient(create_app(broken)) as client:
        response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["status"] == "error"
