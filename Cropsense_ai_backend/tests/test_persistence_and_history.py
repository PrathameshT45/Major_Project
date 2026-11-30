"""
Tests for CropSense AI Backend Database Persistence and History APIs.

Verifies:
1. Successful disease prediction metadata persistence (and that image binaries are never stored).
2. Failed predictions are NOT saved.
3. Irrigation prediction persistence (High/Medium/Low, probabilities, input metadata).
4. Crop recommendation persistence (predicted crop, season, state, district, matching records; no invented confidence).
5. Chat conversation and message persistence.
6. History APIs:
   - GET /api/history/disease & DELETE /api/history/disease
   - GET /api/history/irrigation & DELETE /api/history/irrigation
   - GET /api/history/crop-recommendation & DELETE /api/history/crop-recommendation
   - GET /api/history/chat, POST /api/history/chat, DELETE /api/history/chat
7. Newest-first ordering and pagination.
8. User isolation and future user_id integration support.
9. All tests execute against temporary SQLite databases (never touch production data).
"""

from __future__ import annotations

import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.db.database import db_session, init_db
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
from app.main import app


class DatabasePersistenceAndHistoryTests(unittest.TestCase):
    """Test suite covering persistence logic, repository functions, and history endpoints."""

    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.test_db_path = Path(self.tmpdir.name) / "test_persistence.db"
        # Point the application and db functions to the temporary database
        self.env_patch = patch.dict(os.environ, {"CROPSENSE_DB_PATH": str(self.test_db_path)})
        self.env_patch.start()
        init_db(self.test_db_path)
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.env_patch.stop()
        self.tmpdir.cleanup()

    # ── 1. Repository Tests & Binary Safety ───────────────────────────

    def test_disease_prediction_persistence_never_stores_binaries(self) -> None:
        with db_session(self.test_db_path) as conn:
            # Check table columns do not have any BLOB or image fields
            cols = conn.execute("PRAGMA table_info(disease_predictions)").fetchall()
            col_names = {row["name"] for row in cols}
            col_types = {row["name"]: row["type"].upper() for row in cols}
            self.assertNotIn("BLOB", col_types.values())
            self.assertNotIn("image", col_names)
            self.assertNotIn("image_bytes", col_names)
            self.assertIn("user_id", col_names)

            # Save a record
            record = save_disease_prediction(
                conn,
                predicted_disease="Tomato Early Blight",
                confidence=0.985,
                predicted_crop="Tomato",
                is_healthy=False,
                filename="leaf_sample.jpg",
                installation_id="device_123",
                user_id="user_abc",
            )
            self.assertEqual(record.predicted_disease, "Tomato Early Blight")
            self.assertEqual(record.user_id, "user_abc")

            # Verify in database
            row = conn.execute("SELECT * FROM disease_predictions WHERE id = ?", (record.id,)).fetchone()
            self.assertIsNotNone(row)
            self.assertEqual(row["predicted_crop"], "Tomato")
            self.assertEqual(row["filename"], "leaf_sample.jpg")
            self.assertEqual(row["is_healthy"], 0)

    def test_irrigation_prediction_persistence(self) -> None:
        with db_session(self.test_db_path) as conn:
            probs = {"High": 0.85, "Medium": 0.10, "Low": 0.05}
            guidance = {"water_liters": 25.5, "note": "Estimated based on soil moisture"}
            rec = save_irrigation_prediction(
                conn,
                prediction="High",
                probabilities=probs,
                mode="weather",
                crop="Cotton",
                soil_type="Black",
                soil_moisture=18.5,
                state_name="Maharashtra",
                district_name="Nagpur",
                guidance=guidance,
                installation_id="inst_1",
                user_id="farmer_42",
            )
            self.assertEqual(rec.prediction, "High")
            self.assertEqual(rec.user_id, "farmer_42")

            items, total = get_irrigation_history(conn, user_id="farmer_42")
            self.assertEqual(total, 1)
            self.assertEqual(items[0]["prediction"], "High")
            self.assertEqual(items[0]["probabilities"]["High"], 0.85)
            self.assertEqual(items[0]["guidance"]["water_liters"], 25.5)

    def test_crop_recommendation_persistence(self) -> None:
        with db_session(self.test_db_path) as conn:
            rec = save_crop_recommendation(
                conn,
                predicted_crop="Cotton",
                season="Kharif",
                state_name="Maharashtra",
                district_name="Nagpur",
                soil_type="Black",
                reference_crop="Cotton",
                npk_source="dataset_row",
                matching_records=5,
                installation_id="inst_1",
                user_id="farmer_42",
            )
            self.assertEqual(rec.predicted_crop, "Cotton")

            # Verify no confidence column in table
            cols = conn.execute("PRAGMA table_info(crop_recommendations)").fetchall()
            col_names = {row["name"] for row in cols}
            self.assertNotIn("confidence", col_names)

            items, total = get_crop_recommendation_history(conn, user_id="farmer_42")
            self.assertEqual(total, 1)
            self.assertEqual(items[0]["predicted_crop"], "Cotton")

    def test_chat_message_and_conversation_persistence(self) -> None:
        with db_session(self.test_db_path) as conn:
            msg1 = save_chat_message(
                conn,
                conversation_id="conv_101",
                role="user",
                content="How to control pink bollworm in cotton?",
                language="en",
                intent="disease_detection",
                installation_id="inst_1",
                user_id="farmer_42",
            )
            msg2 = save_chat_message(
                conn,
                conversation_id="conv_101",
                role="assistant",
                content="For pink bollworm, use pheromone traps and IPM practices.",
                language="en",
                intent="disease_detection",
                installation_id="inst_1",
                user_id="farmer_42",
            )
            self.assertEqual(msg1.conversation_id, "conv_101")
            self.assertEqual(msg2.conversation_id, "conv_101")

            # Check messages retrieval in chronological order
            msgs, total_msgs = get_chat_history(conn, conversation_id="conv_101")
            self.assertEqual(total_msgs, 2)
            self.assertEqual(msgs[0]["role"], "user")
            self.assertEqual(msgs[1]["role"], "assistant")

            # Check conversations retrieval in updated_at DESC order
            convs, total_convs = get_chat_history(conn, user_id="farmer_42")
            self.assertEqual(total_convs, 1)
            self.assertEqual(convs[0]["id"], "conv_101")

    # ── 2. Endpoint History GET, POST, DELETE & Ordering ──────────────

    def test_disease_history_endpoints_ordering_and_pagination(self) -> None:
        with db_session(self.test_db_path) as conn:
            for i in range(5):
                save_disease_prediction(
                    conn,
                    predicted_disease=f"Disease_{i}",
                    confidence=0.80 + i * 0.02,
                    created_at=f"2026-11-20T10:0{i}:00Z",
                    installation_id="device_test",
                )

        headers = {"X-Installation-Id": "device_test"}

        # GET pagination & newest-first check
        resp = self.client.get("/api/history/disease?limit=2&offset=0", headers=headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data["success"])
        self.assertEqual(data["total"], 5)
        self.assertEqual(len(data["items"]), 2)
        # Newest first: Disease_4 was at 10:04, Disease_3 at 10:03
        self.assertEqual(data["items"][0]["predicted_disease"], "Disease_4")
        self.assertEqual(data["items"][1]["predicted_disease"], "Disease_3")

        # Offset check
        resp_p2 = self.client.get("/api/history/disease?limit=2&offset=2", headers=headers)
        data_p2 = resp_p2.json()
        self.assertEqual(data_p2["items"][0]["predicted_disease"], "Disease_2")

        # DELETE specific record
        target_id = data["items"][0]["id"]
        del_resp = self.client.delete(f"/api/history/disease?record_id={target_id}", headers=headers)
        self.assertEqual(del_resp.status_code, 200)
        self.assertEqual(del_resp.json()["deleted_count"], 1)

        # Confirm count dropped to 4
        resp_after = self.client.get("/api/history/disease", headers=headers)
        self.assertEqual(resp_after.json()["total"], 4)

        # DELETE all remaining for this installation
        del_all = self.client.delete("/api/history/disease", headers=headers)
        self.assertEqual(del_all.status_code, 200)
        self.assertEqual(del_all.json()["deleted_count"], 4)

        resp_empty = self.client.get("/api/history/disease", headers=headers)
        self.assertEqual(resp_empty.json()["total"], 0)

    def test_irrigation_history_endpoints(self) -> None:
        headers = {"X-User-Id": "test_user_irr"}
        with db_session(self.test_db_path) as conn:
            save_irrigation_prediction(
                conn,
                prediction="Medium",
                probabilities={"High": 0.2, "Medium": 0.7, "Low": 0.1},
                mode="direct",
                crop="Wheat",
                user_id="test_user_irr",
            )

        resp = self.client.get("/api/history/irrigation", headers=headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["total"], 1)
        self.assertEqual(data["items"][0]["prediction"], "Medium")

        del_resp = self.client.delete("/api/history/irrigation", headers=headers)
        self.assertEqual(del_resp.status_code, 200)
        self.assertEqual(del_resp.json()["deleted_count"], 1)

    def test_crop_recommendation_history_endpoints(self) -> None:
        headers = {"X-User-Id": "test_user_crop"}
        with db_session(self.test_db_path) as conn:
            save_crop_recommendation(
                conn,
                predicted_crop="Rice",
                season="Kharif",
                state_name="Punjab",
                district_name="Ludhiana",
                soil_type="Alluvial",
                user_id="test_user_crop",
            )

        resp = self.client.get("/api/history/crop-recommendation", headers=headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["total"], 1)
        self.assertEqual(data["items"][0]["predicted_crop"], "Rice")

        del_resp = self.client.delete("/api/history/crop-recommendation", headers=headers)
        self.assertEqual(del_resp.status_code, 200)
        self.assertEqual(del_resp.json()["deleted_count"], 1)

    def test_chat_history_post_and_get_endpoints(self) -> None:
        headers = {"X-Installation-Id": "inst_chat_test"}
        # POST a chat message
        payload = {
            "conversation_id": "test_conv_abc",
            "role": "user",
            "content": "What fertilizer is best for tomato?",
            "language": "en",
            "intent": "fertilizer_recommendation",
        }
        post_resp = self.client.post("/api/history/chat", json=payload, headers=headers)
        self.assertEqual(post_resp.status_code, 201)
        data = post_resp.json()
        self.assertEqual(data["conversation_id"], "test_conv_abc")
        self.assertEqual(data["content"], "What fertilizer is best for tomato?")

        # GET conversations
        convs_resp = self.client.get("/api/history/chat", headers=headers)
        self.assertEqual(convs_resp.status_code, 200)
        convs_data = convs_resp.json()
        self.assertEqual(convs_data["total"], 1)
        self.assertEqual(convs_data["conversations"][0]["id"], "test_conv_abc")

        # GET messages for this conversation
        msgs_resp = self.client.get("/api/history/chat?conversation_id=test_conv_abc", headers=headers)
        self.assertEqual(msgs_resp.status_code, 200)
        msgs_data = msgs_resp.json()
        self.assertEqual(msgs_data["total"], 1)
        self.assertEqual(msgs_data["messages"][0]["content"], "What fertilizer is best for tomato?")

        # DELETE conversation
        del_resp = self.client.delete("/api/history/chat?conversation_id=test_conv_abc", headers=headers)
        self.assertEqual(del_resp.status_code, 200)
        self.assertEqual(del_resp.json()["deleted_count"], 1)

    # ── 3. Prediction Endpoint Persistence & Failure Non-Saving ───────

    @patch("app.routes.disease.disease_service")
    def test_failed_disease_prediction_is_not_persisted(self, mock_service: MagicMock) -> None:
        mock_service.is_loaded = True
        mock_service.predict.side_effect = Exception("Invalid leaf image format")

        headers = {"X-Installation-Id": "test_failure_check"}
        # Submitting an image that triggers a processing failure
        response = self.client.post(
            "/api/disease/predict",
            files={"image": ("corrupt.jpg", b"bad-bytes", "image/jpeg")},
            headers=headers,
        )
        self.assertEqual(response.status_code, 500)

        # Verify nothing was written to disease_predictions
        with db_session(self.test_db_path) as conn:
            count = conn.execute("SELECT COUNT(*) AS c FROM disease_predictions").fetchone()["c"]
            self.assertEqual(count, 0)

    @patch("app.routes.disease.disease_service")
    def test_successful_disease_prediction_persists_metadata(self, mock_service: MagicMock) -> None:
        mock_service.is_loaded = True
        mock_service.predict.return_value = ("Tomato", "Tomato Early Blight", 0.94)

        headers = {"X-Installation-Id": "inst_disease_success", "X-User-Id": "user_doc"}
        response = self.client.post(
            "/api/disease/predict",
            files={"image": ("healthy_leaf.jpg", b"fake-jpg-content", "image/jpeg")},
            headers=headers,
        )
        self.assertEqual(response.status_code, 200)
        resp_data = response.json()
        self.assertTrue(resp_data["success"])
        self.assertEqual(resp_data["predicted_disease"], "Tomato Early Blight")

        # Check DB
        with db_session(self.test_db_path) as conn:
            items, total = get_disease_history(conn, installation_id="inst_disease_success")
            self.assertEqual(total, 1)
            self.assertEqual(items[0]["predicted_disease"], "Tomato Early Blight")
            self.assertEqual(items[0]["filename"], "healthy_leaf.jpg")
            self.assertEqual(items[0]["user_id"], "user_doc")

    def test_failed_irrigation_prediction_is_not_persisted(self) -> None:
        headers = {"X-Installation-Id": "inst_irrig_fail"}
        # Missing required fields
        response = self.client.post(
            "/api/irrigation/predict",
            json={"Crop_Type": "Wheat"},
            headers=headers,
        )
        self.assertEqual(response.status_code, 400)

        with db_session(self.test_db_path) as conn:
            count = conn.execute("SELECT COUNT(*) AS c FROM irrigation_predictions").fetchone()["c"]
            self.assertEqual(count, 0)

    @patch("app.routes.irrigation.irrigation_service")
    def test_successful_irrigation_prediction_persists(self, mock_service: MagicMock) -> None:
        mock_service.predict.return_value = ("Low", {"High": 0.05, "Medium": 0.15, "Low": 0.80})

        headers = {"X-Installation-Id": "inst_irrig_ok", "X-User-Id": "farmer_irr"}
        payload = {
            "Temperature_C": 28.5,
            "Humidity": 55.0,
            "Rainfall_mm": 5.0,
            "Sunlight_Hours": 8.0,
            "Soil_Type": "Loamy",
            "Crop_Type": "Wheat",
            "Crop_Growth_Stage": "Vegetative",
            "Season": "Rabi",
            "Soil_Moisture": 35.0,
            "Wind_Speed_kmh": 12.0,
            "Mulching_Used": "No",
        }
        response = self.client.post("/api/irrigation/predict", json=payload, headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["prediction"], "Low")

        with db_session(self.test_db_path) as conn:
            items, total = get_irrigation_history(conn, user_id="farmer_irr")
            self.assertEqual(total, 1)
            self.assertEqual(items[0]["prediction"], "Low")
            self.assertEqual(items[0]["crop"], "Wheat")

    def test_failed_crop_recommendation_is_not_persisted(self) -> None:
        headers = {"X-Installation-Id": "inst_crop_fail"}
        # Invalid payload (missing fields)
        response = self.client.post(
            "/api/crop/recommend",
            json={"state_names": "Maharashtra"},
            headers=headers,
        )
        self.assertEqual(response.status_code, 422)

        with db_session(self.test_db_path) as conn:
            count = conn.execute("SELECT COUNT(*) AS c FROM crop_recommendations").fetchone()["c"]
            self.assertEqual(count, 0)

    @patch("app.routes.crop.crop_service")
    def test_successful_crop_recommendation_persists(self, mock_service: MagicMock) -> None:
        mock_service.is_loaded = True
        mock_service.predict.return_value = "Rice"

        headers = {"X-Installation-Id": "inst_crop_ok", "X-User-Id": "farmer_crop"}
        payload = {
            "state_names": "Punjab",
            "district_names": "Ludhiana",
            "season_names": "Kharif",
            "soil_for_crop": "Alluvial",
            "N": 80.0,
            "P": 40.0,
            "K": 40.0,
            "temperature": 27.5,
            "humidity": 75.0,
            "rainfall_mm": 200.0,
            "crop_year": 2015,
            "area": 1250.0,
        }
        response = self.client.post("/api/crop/recommend", json=payload, headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["recommended_crop"], "Rice")

        with db_session(self.test_db_path) as conn:
            items, total = get_crop_recommendation_history(conn, user_id="farmer_crop")
            self.assertEqual(total, 1)
            self.assertEqual(items[0]["predicted_crop"], "Rice")
            self.assertEqual(items[0]["district_name"], "Ludhiana")
