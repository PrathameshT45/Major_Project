"""
CropSense AI — SQLite Connection, Session Management & Safe Initialization.

Uses Python's built-in `sqlite3` module (compatible with all existing backend
dependencies without requiring SQLAlchemy).
"""

from __future__ import annotations

import logging
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

from app.db.models import MIGRATION_STATEMENTS, SCHEMA_STATEMENTS

logger = logging.getLogger(__name__)

_BACKEND_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DB_PATH = _BACKEND_ROOT / "data" / "cropsense.db"


def get_db_path() -> Path:
    """Return the configured SQLite database path (defaults to data/cropsense.db)."""
    configured = os.getenv("CROPSENSE_DB_PATH", "").strip()
    if configured:
        return Path(configured)
    return DEFAULT_DB_PATH


def get_connection(db_path: Path | str | None = None) -> sqlite3.Connection:
    """
    Open a configured SQLite connection with foreign keys enabled.

    Creates parent directories automatically for file-backed databases.
    """
    target = str(db_path) if db_path is not None else str(get_db_path())
    if target != ":memory:":
        Path(target).parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(target, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    if target != ":memory:":
        conn.execute("PRAGMA journal_mode = WAL;")
    return conn


@contextmanager
def db_session(
    db_path: Path | str | None = None,
) -> Generator[sqlite3.Connection, None, None]:
    """Context manager providing a transactional SQLite connection."""
    conn = get_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_db() -> Generator[sqlite3.Connection, None, None]:
    """FastAPI dependency yielding a transactional SQLite connection."""
    with db_session() as conn:
        yield conn


def init_db(db_path: Path | str | None = None) -> Path:
    """
    Safely initialize all SQLite tables and indexes if they do not exist.

    Idempotent: safe to call repeatedly on application startup.
    """
    resolved = Path(db_path) if db_path is not None else get_db_path()
    with db_session(resolved) as conn:
        for statement in SCHEMA_STATEMENTS:
            if "INDEX" in statement and "idx_" in statement and "_user" in statement:
                continue
            conn.execute(statement)
        # Apply non-destructive migrations for existing databases
        for migration in MIGRATION_STATEMENTS:
            try:
                conn.execute(migration)
            except sqlite3.OperationalError:
                # Column already exists
                pass
        # Now create user indexes safely after columns are ensured
        for statement in SCHEMA_STATEMENTS:
            if "INDEX" in statement and "idx_" in statement and "_user" in statement:
                conn.execute(statement)
    logger.info("SQLite database initialized at %s", resolved)
    return resolved
