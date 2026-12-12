from fastapi.testclient import TestClient


def test_health_liveness(client: TestClient) -> None:
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["backend"] == "sqlite"


def test_health_db_readiness(client: TestClient) -> None:
    resp = client.get("/api/v1/health/db")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["dialect"] == "sqlite"


def test_health_all_databases(client: TestClient) -> None:
    resp = client.get("/api/v1/health/databases")
    assert resp.status_code == 200
    data = resp.json()
    assert data["sqlite"]["status"] == "ok"
    assert data["snowflake"]["status"] == "not_configured"
