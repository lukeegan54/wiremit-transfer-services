"""Shared fixtures. API tests run against a REAL PostgreSQL, not a mock.

Set POSTGRES_* (see .env.example). The database name MUST end in ``_test``
because every test wipes and recreates the ``public`` schema.
"""
from pathlib import Path

import psycopg
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def settings() -> Settings:
    s = Settings.from_env()
    if not s.dbname.endswith("_test"):
        pytest.exit(
            f"Refusing to run: POSTGRES_DB={s.dbname!r} does not end in '_test'. "
            "Tests drop all tables, so point them at a dedicated test database.",
            returncode=2,
        )
    return s


@pytest.fixture
def fresh_db(settings: Settings) -> Settings:
    """Rebuild schema.sql + seed.sql from scratch so each test starts identical."""
    with psycopg.connect(settings.conninfo, autocommit=True) as conn:
        conn.execute("DROP SCHEMA public CASCADE")
        conn.execute("CREATE SCHEMA public")
        conn.execute((ROOT / "schema.sql").read_text(encoding="utf-8"))
        conn.execute((ROOT / "seed.sql").read_text(encoding="utf-8"))
    return settings


@pytest.fixture
def client(fresh_db: Settings):
    with TestClient(create_app(fresh_db)) as test_client:
        yield test_client
