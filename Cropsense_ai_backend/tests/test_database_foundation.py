"""Tests for the CropSense AI SQLite database foundation."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from app.db import (
    EXPECTED_TABLES,
    db_session,
    get_db,
    get_db_path,
    init_db,
)


class DatabaseFoundationTests(unittest.TestCase):
    """Verify SQLite database configuration, schema creation, and session behavior."""

    def test_init_db_creates_expected_tables_idempotently(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db_file = Path(tmpdir) / "nested" / "test_cropsense.db"
            resolved = init_db(db_file)
            self.assertEqual(resolved, db_file)
            self.assertTrue(db_file.exists())

            # Calling init_db again must remain safe and idempotent
            init_db(db_file)

            with db_session(db_file) as conn:
                rows = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                ).fetchall()
                table_names = {row["name"] for row in rows}
                for expected in EXPECTED_TABLES:
                    self.assertIn(expected, table_names)

    def test_disease_table_stores_metadata_only_no_binary_columns(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db_file = Path(tmpdir) / "metadata_only.db"
            init_db(db_file)
            with db_session(db_file) as conn:
                cols = conn.execute("PRAGMA table_info(disease_predictions)").fetchall()
                col_types = {row["name"]: row["type"].upper() for row in cols}
                self.assertNotIn("BLOB", col_types.values())
                self.assertNotIn("image", col_types)
                self.assertNotIn("image_bytes", col_types)
                self.assertIn("predicted_disease", col_types)
                self.assertIn("confidence", col_types)

    def test_foreign_keys_and_chat_cascade_delete(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db_file = Path(tmpdir) / "cascade.db"
            init_db(db_file)
            with db_session(db_file) as conn:
                conn.execute(
                    "INSERT INTO chat_conversations (id, title, language, created_at, updated_at) "
                    "VALUES (?, ?, ?, ?, ?)",
                    ("conv-1", "Tomato query", "en", "2026-11-27T10:00:00Z", "2026-11-27T10:00:00Z"),
                )
                conn.execute(
                    "INSERT INTO chat_messages (id, conversation_id, role, content, intent, language, source, created_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    ("msg-1", "conv-1", "farmer", "Why are tomato leaves yellow?", "disease_detection", "en", "template", "2026-11-27T10:00:01Z"),
                )
                conn.execute("DELETE FROM chat_conversations WHERE id = ?", ("conv-1",))
                remaining = conn.execute(
                    "SELECT COUNT(*) AS cnt FROM chat_messages WHERE conversation_id = ?",
                    ("conv-1",),
                ).fetchone()
                self.assertEqual(remaining["cnt"], 0)

    def test_get_db_path_honors_environment_override(self) -> None:
        original = os.environ.get("CROPSENSE_DB_PATH")
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                custom_path = str(Path(tmpdir) / "override.db")
                os.environ["CROPSENSE_DB_PATH"] = custom_path
                self.assertEqual(str(get_db_path()), custom_path)
                gen = get_db()
                conn = next(gen)
                self.assertIsNotNone(conn)
                try:
                    next(gen)
                except StopIteration:
                    pass
        finally:
            if original is None:
                os.environ.pop("CROPSENSE_DB_PATH", None)
            else:
                os.environ["CROPSENSE_DB_PATH"] = original


if __name__ == "__main__":
    unittest.main()
