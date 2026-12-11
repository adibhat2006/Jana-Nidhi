"""API tests for health endpoint."""

from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from app.db import get_db
from app.main import app


def test_health_ok():
    """GET /health returns 200 and db=true when database is reachable."""
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "db": True}


def test_health_db_failure():
    """GET /health returns 503 and db=false when database ping fails."""

    class FailingSession:
        def execute(self, *_args, **_kwargs):
            raise SQLAlchemyError("Database unreachable")

    def override_get_db():
        yield FailingSession()

    app.dependency_overrides[get_db] = override_get_db
    try:
        client = TestClient(app)
        response = client.get("/health")
        assert response.status_code == 503
        assert response.json() == {"status": "error", "db": False}
    finally:
        app.dependency_overrides.clear()
