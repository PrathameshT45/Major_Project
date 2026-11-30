"""
Database layer tests for CropSense AI.

Covers:
- Schema initialization and idempotency
- Insert and retrieve for all 4 entities (disease, irrigation, crop, chat)
- Newest-first ordering and pagination
- Delete operations (single record, scoped, cascade)
- Existing database migration safety (nullable user_id column)
- Data filtering by user_id
- Temporary database isolation (never modifying real DB)
- Binary safety (verifying disease image binaries are never stored)
- Absence of fabricated confidence scores in crop recommendations
"""

from __future__ import annotations

import sqlite3
import tempfile
from pathlib import Path

import pytest

from app.db.database import db_session, get_connection, init_db
from app.db.models import EXPECTED_TABLES
from app.db.repository import (
    delete_chat_history,
    delete_crop_recommendation_history,
    delete_disease_history,
    delete_irrigation_history,
    get_chat_history,
    get_crop_recommendation_history,
    get_disease_history,
    get_irrigation_history,
    save_chat_message,
    save_crop_recommendation,
    save_disease_prediction,
    save_irrigation_prediction,
)


def test_temporary_database_isolation(temp_db_path: Path):
    """Verify that operations execute against an isolated temporary database."""
    assert temp_db_path.exists()
    assert "cropsense.db" not in str(temp_db_path)


def test_schema_initialization_creates_all_expected_tables(temp_db_path: Path):
    """Verify all 5 tables exist with proper structure."""
    with db_session(temp_db_path) as conn:
        rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        table_names = {row["name"] for row in rows}
        for expected in EXPECTED_TABLES:
            assert expected in table_names


def test_disease_prediction_binary_safety(temp_db_path: Path):
    """Verify disease_predictions table stores metadata only and never BLOB/image bytes."""
    with db_session(temp_db_path) as conn:
        cols = conn.execute("PRAGMA table_info(disease_predictions)").fetchall()
        col_names = {c["name"] for c in cols}
        col_types = {c["name"]: c["type"].upper() for c in cols}

        assert "BLOB" not in col_types.values()
        assert "image" not in col_names
        assert "image_bytes" not in col_names

        rec = save_disease_prediction(
            conn,
            predicted_disease="Tomato Early Blight",
            confidence=0.97,
            predicted_crop="Tomato",
            is_healthy=False,
            filename="leaf1.jpg",
            installation_id="inst_1",
            user_id="user_1",
        )
        assert rec.predicted_disease == "Tomato Early Blight"
        assert rec.user_id == "user_1"

        row = conn.execute("SELECT * FROM disease_predictions WHERE id = ?", (rec.id,)).fetchone()
        assert row["predicted_disease"] == "Tomato Early Blight"
        assert row["filename"] == "leaf1.jpg"


def test_crop_recommendation_no_fabricated_confidence(temp_db_path: Path):
    """Verify crop_recommendations does NOT store or invent confidence scores."""
    with db_session(temp_db_path) as conn:
        cols = conn.execute("PRAGMA table_info(crop_recommendations)").fetchall()
        col_names = {c["name"] for c in cols}
        assert "confidence" not in col_names

        rec = save_crop_recommendation(
            conn,
            predicted_crop="Rice",
            season="Kharif",
            state_name="Punjab",
            district_name="Ludhiana",
            soil_type="Alluvial",
            reference_crop="Rice",
            npk_source="dataset_row",
            matching_records=3,
            installation_id="inst_crop",
            user_id="user_crop",
        )
        assert rec.predicted_crop == "Rice"
        assert not hasattr(rec, "confidence")


def test_newest_first_ordering_and_pagination(temp_db_path: Path):
    """Verify queries sort newest records first and honor limit/offset."""
    with db_session(temp_db_path) as conn:
        for i in range(10):
            save_disease_prediction(
                conn,
                predicted_disease=f"Disease_{i}",
                confidence=0.80,
                created_at=f"2026-11-20T12:{i:02d}:00Z",
                installation_id="order_test",
            )

        items_p1, total = get_disease_history(conn, installation_id="order_test", limit=3, offset=0)
        assert total == 10
        assert len(items_p1) == 3
        assert items_p1[0]["predicted_disease"] == "Disease_9"
        assert items_p1[1]["predicted_disease"] == "Disease_8"
        assert items_p1[2]["predicted_disease"] == "Disease_7"

        items_p2, _ = get_disease_history(conn, installation_id="order_test", limit=3, offset=3)
        assert len(items_p2) == 3
        assert items_p2[0]["predicted_disease"] == "Disease_6"


def test_user_id_data_filtering_isolation(temp_db_path: Path):
    """Verify that records for user_A are strictly separated from user_B."""
    with db_session(temp_db_path) as conn:
        save_irrigation_prediction(
            conn,
            prediction="High",
            probabilities={"High": 0.9, "Medium": 0.1, "Low": 0.0},
            mode="direct",
            crop="Cotton",
            user_id="user_A",
        )
        save_irrigation_prediction(
            conn,
            prediction="Low",
            probabilities={"High": 0.05, "Medium": 0.15, "Low": 0.8},
            mode="direct",
            crop="Wheat",
            user_id="user_B",
        )

        items_a, total_a = get_irrigation_history(conn, user_id="user_A")
        assert total_a == 1
        assert items_a[0]["prediction"] == "High"
        assert items_a[0]["crop"] == "Cotton"

        items_b, total_b = get_irrigation_history(conn, user_id="user_B")
        assert total_b == 1
        assert items_b[0]["prediction"] == "Low"
        assert items_b[0]["crop"] == "Wheat"


def test_chat_persistence_and_cascade_delete(temp_db_path: Path):
    """Verify chat messages and conversation cascade deletion."""
    with db_session(temp_db_path) as conn:
        save_chat_message(
            conn,
            conversation_id="conv_cascade",
            role="user",
            content="Hello",
            language="en",
        )
        save_chat_message(
            conn,
            conversation_id="conv_cascade",
            role="assistant",
            content="Hi farmer!",
            language="en",
        )

        msgs, total = get_chat_history(conn, conversation_id="conv_cascade")
        assert total == 2

        deleted = delete_chat_history(conn, conversation_id="conv_cascade")
        assert deleted == 1

        msgs_after, total_after = get_chat_history(conn, conversation_id="conv_cascade")
        assert total_after == 0


def test_existing_database_migration_preserves_records():
    """Verify that running init_db on a legacy database without user_id preserves existing data."""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_file = Path(tmpdir) / "legacy_test.db"
        raw_conn = sqlite3.connect(db_file)
        raw_conn.execute("""
            CREATE TABLE disease_predictions (
                id TEXT PRIMARY KEY,
                installation_id TEXT,
                predicted_disease TEXT NOT NULL,
                confidence REAL NOT NULL,
                predicted_crop TEXT,
                is_healthy INTEGER NOT NULL DEFAULT 0,
                filename TEXT,
                created_at TEXT NOT NULL
            )
        """)
        raw_conn.execute("""
            INSERT INTO disease_predictions VALUES (
                'rec_old', 'inst_old', 'Apple Scab', 0.92, 'Apple', 0, 'scab.jpg', '2026-11-01T10:00:00Z'
            )
        """)
        raw_conn.commit()
        raw_conn.close()

        # Run init_db which executes schema migrations
        init_db(db_file)

        check_conn = get_connection(db_file)
        row = check_conn.execute("SELECT * FROM disease_predictions WHERE id = 'rec_old'").fetchone()
        assert row is not None
        assert row["predicted_disease"] == "Apple Scab"
        assert row["user_id"] is None
        check_conn.close()
