"""Shared pytest fixtures for seeded API and golden tests (isolated from .env)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.db import Base, get_db
from app.main import app
from app.seed import seed_all
from app.seed_real_schemes import seed_real_schemes


@pytest.fixture(autouse=True)
def _isolate_settings_from_env(monkeypatch):
    """Ensure tests ignore local .env values and use deterministic test settings."""
    monkeypatch.setattr(settings, "env", "test")
    monkeypatch.setattr(settings, "jwt_secret", "pytest-isolated-jwt-secret")
    monkeypatch.setattr(settings, "admin_email", "pytest-admin@example.org")
    monkeypatch.setattr(settings, "admin_password", "pytest-isolated-pass")
    monkeypatch.setattr(settings, "email_enabled", False)
    monkeypatch.setattr(settings, "sms_enabled", False)


@pytest.fixture()
def seeded_client(tmp_path):
    """Provide a TestClient backed by a fresh, seeded SQLite database."""
    db_path = tmp_path / "test_jana_nidhi.db"
    engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        seed_all(db)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        yield TestClient(app), TestingSessionLocal
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


@pytest.fixture()
def real_client(tmp_path):
    """Provide a TestClient backed by a fresh SQLite DB seeded with real schemes."""
    db_path = tmp_path / "real_golden.db"
    engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestingSessionLocal() as db:
        seed_real_schemes(db)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
