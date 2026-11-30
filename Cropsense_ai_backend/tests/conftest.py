"""
CropSense AI — Reusable Pytest Fixtures.

Configures isolated temporary SQLite databases and FastAPI TestClient instances
for testing without accessing or modifying the real application database.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Generator

import pytest
from fastapi.testclient import TestClient

from app.db.database import db_session, get_connection, init_db
from app.main import app


@pytest.fixture
def temp_db_path() -> Generator[Path, None, None]:
    """Provide a fresh isolated SQLite database path inside a temporary directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_pytest.db"
        # Set environment variable so the entire app connects to this isolated database
        old_env = os.environ.get("CROPSENSE_DB_PATH")
        os.environ["CROPSENSE_DB_PATH"] = str(db_path)
        init_db(db_path)
        try:
            yield db_path
        finally:
            if old_env is not None:
                os.environ["CROPSENSE_DB_PATH"] = old_env
            else:
                os.environ.pop("CROPSENSE_DB_PATH", None)


@pytest.fixture
def db_conn(temp_db_path: Path) -> Generator:
    """Provide a transactional database connection to the temporary database."""
    with db_session(temp_db_path) as conn:
        yield conn


@pytest.fixture
def client(temp_db_path: Path) -> Generator[TestClient, None, None]:
    """Provide a FastAPI TestClient wired to the temporary database."""
    with TestClient(app) as test_client:
        yield test_client
