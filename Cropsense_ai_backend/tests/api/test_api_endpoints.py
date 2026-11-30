"""
API endpoint tests for CropSense AI.

Covers:
- Health and status endpoints
- Prediction endpoints (disease, irrigation, crop recommendation)
- Validation failure tests (confirming failed predictions are NOT stored)
- History API endpoints (GET, POST, DELETE across all categories)
- Multilingual chatbot queries (English, Hindi, Kannada, Marathi)
- Follow-up chat context preservation
"""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from app.db.database import db_session


# ── Health & Startup ──────────────────────────────────────────────

def test_health_check_endpoint(client: TestClient):
    """Verify backend health check returns status 200 and healthy payload."""
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "healthy"}


def test_model_status_endpoint(client: TestClient):
    """Verify ML model status reports readiness."""
    resp = client.get("/api/model-status")
    assert resp.status_code == 200
    data = resp.json()
    assert "crop_model" in data
    assert "disease_model" in data
    assert "irrigation_model" in data


# ── Prediction Validation & Non-Persistence On Failure ────────────

def test_disease_prediction_failure_not_persisted(client: TestClient, temp_db_path):
    """Verify that invalid/corrupt image submissions fail and write nothing to the database."""
    headers = {"X-Installation-Id": "inst_fail_test"}
    resp = client.post(
        "/api/disease/predict",
        files={"image": ("bad.jpg", b"not-a-valid-image", "image/jpeg")},
        headers=headers,
    )
    assert resp.status_code == 422

    with db_session(temp_db_path) as conn:
        count = conn.execute("SELECT COUNT(*) AS c FROM disease_predictions").fetchone()["c"]
        assert count == 0


@patch("app.routes.disease.disease_service")
def test_disease_prediction_success_persists_metadata(mock_service: MagicMock, client: TestClient, temp_db_path):
    """Verify successful disease prediction persists metadata only."""
    mock_service.is_loaded = True
    mock_service.predict.return_value = ("Tomato", "Tomato Early Blight", 0.96)

    headers = {"X-Installation-Id": "inst_ok_test", "X-User-Id": "user_doc"}
    resp = client.post(
        "/api/disease/predict",
        files={"image": ("leaf.jpg", b"fake-jpeg-bytes", "image/jpeg")},
        headers=headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["predicted_disease"] == "Tomato Early Blight"

    with db_session(temp_db_path) as conn:
        row = conn.execute("SELECT * FROM disease_predictions WHERE installation_id = 'inst_ok_test'").fetchone()
        assert row is not None
        assert row["predicted_disease"] == "Tomato Early Blight"
        assert row["filename"] == "leaf.jpg"
        assert row["user_id"] == "user_doc"


def test_irrigation_prediction_failure_not_persisted(client: TestClient, temp_db_path):
    """Verify missing required parameters fail validation and write nothing."""
    headers = {"X-Installation-Id": "inst_irrig_fail"}
    resp = client.post(
        "/api/irrigation/predict",
        json={"Crop_Type": "Wheat"},
        headers=headers,
    )
    assert resp.status_code == 400

    with db_session(temp_db_path) as conn:
        count = conn.execute("SELECT COUNT(*) AS c FROM irrigation_predictions").fetchone()["c"]
        assert count == 0


@patch("app.routes.irrigation.irrigation_service")
def test_irrigation_prediction_success_persists(mock_service: MagicMock, client: TestClient, temp_db_path):
    """Verify successful irrigation prediction persists classification and probabilities."""
    mock_service.predict.return_value = ("High", {"High": 0.88, "Medium": 0.08, "Low": 0.04})

    headers = {"X-Installation-Id": "inst_irrig_ok", "X-User-Id": "user_irr"}
    payload = {
        "Temperature_C": 31.0,
        "Humidity": 40.0,
        "Rainfall_mm": 0.0,
        "Sunlight_Hours": 9.0,
        "Soil_Type": "Sandy",
        "Crop_Type": "Cotton",
        "Crop_Growth_Stage": "Flowering",
        "Season": "Kharif",
        "Soil_Moisture": 14.0,
        "Wind_Speed_kmh": 15.0,
        "Mulching_Used": "No",
    }
    resp = client.post("/api/irrigation/predict", json=payload, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["prediction"] == "High"

    with db_session(temp_db_path) as conn:
        row = conn.execute("SELECT * FROM irrigation_predictions WHERE user_id = 'user_irr'").fetchone()
        assert row is not None
        assert row["prediction"] == "High"
        assert row["mode"] == "direct"


def test_crop_recommendation_failure_not_persisted(client: TestClient, temp_db_path):
    """Verify crop recommendation validation error writes nothing."""
    headers = {"X-Installation-Id": "inst_crop_fail"}
    resp = client.post("/api/crop/recommend", json={"N": 50}, headers=headers)
    assert resp.status_code == 422

    with db_session(temp_db_path) as conn:
        count = conn.execute("SELECT COUNT(*) AS c FROM crop_recommendations").fetchone()["c"]
        assert count == 0


@patch("app.routes.crop.crop_service")
def test_crop_recommendation_success_persists(mock_service: MagicMock, client: TestClient, temp_db_path):
    """Verify successful crop recommendation writes metadata and no fake confidence."""
    mock_service.is_loaded = True
    mock_service.predict.return_value = "Maize"

    headers = {"X-User-Id": "user_crop_1"}
    payload = {
        "state_names": "Karnataka",
        "district_names": "Belagavi",
        "season_names": "Kharif",
        "soil_for_crop": "Black",
        "N": 90.0,
        "P": 50.0,
        "K": 40.0,
        "temperature": 26.0,
        "humidity": 65.0,
        "rainfall_mm": 150.0,
        "crop_year": 2015,
        "area": 500.0,
    }
    resp = client.post("/api/crop/recommend", json=payload, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["recommended_crop"] == "Maize"

    with db_session(temp_db_path) as conn:
        row = conn.execute("SELECT * FROM crop_recommendations WHERE user_id = 'user_crop_1'").fetchone()
        assert row is not None
        assert row["predicted_crop"] == "Maize"


# ── Multilingual Chatbot Queries ──────────────────────────────────

def test_chatbot_english_query(client: TestClient):
    """Verify agricultural query processing in English."""
    resp = client.post(
        "/api/nlp/query",
        json={"message": "What is the best irrigation practice for wheat?", "language": "en"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert len(data["response"]) > 0


def test_chatbot_hindi_pest_query(client: TestClient):
    """Verify Hindi pest query understanding (सुंडी / इल्ली)."""
    resp = client.post(
        "/api/nlp/query",
        json={"message": "कपास में गुलाबी सुंडी का नियंत्रण कैसे करें?", "language": "hi"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert "disease" in data["intent"] or "crop" in data["intent"]


def test_chatbot_kannada_query(client: TestClient):
    """Verify Kannada agricultural query processing."""
    resp = client.post(
        "/api/nlp/query",
        json={"message": "ಭತ್ತದ ಬೆಳೆಗೆ ಗೊಬ್ಬರ ಎಷ್ಟು ಹಾಕಬೇಕು?", "language": "kn"},
    )
    assert resp.status_code == 200
    assert resp.json()["success"] is True


def test_chatbot_marathi_pest_query(client: TestClient):
    """Verify Marathi pest query understanding (बोंडअळी)."""
    resp = client.post(
        "/api/nlp/query",
        json={"message": "कापसावरील बोंडअळी कशी रोखावी?", "language": "mr"},
    )
    assert resp.status_code == 200
    assert resp.json()["success"] is True


def test_chatbot_multi_turn_follow_up_context(client: TestClient):
    """Verify multi-turn history context passes into the NLP assistant."""
    history = [
        {"role": "user", "text": "What crops are good in sandy soil?"},
        {"role": "assistant", "text": "Crops like groundnut and pearl millet perform well in sandy soils."},
    ]
    resp = client.post(
        "/api/nlp/query",
        json={
            "message": "How often should I water them?",
            "language": "en",
            "history": history,
        },
    )
    assert resp.status_code == 200
    assert resp.json()["success"] is True


# ── History API Endpoints (GET, POST, DELETE) ─────────────────────

def test_history_crud_workflows(client: TestClient):
    """Verify full CRUD workflow across disease, irrigation, crop, and chat history."""
    headers = {"X-User-Id": "history_tester"}

    # 1. Chat POST and GET
    chat_payload = {
        "conversation_id": "conv_test_101",
        "role": "farmer",
        "content": "Can I spray pesticide during rain?",
        "language": "en",
        "intent": "crop_recommendation",
    }
    post_chat = client.post("/api/history/chat", json=chat_payload, headers=headers)
    assert post_chat.status_code == 201

    get_chat = client.get("/api/history/chat?conversation_id=conv_test_101", headers=headers)
    assert get_chat.status_code == 200
    assert len(get_chat.json()["messages"]) == 1

    # 2. Disease GET & DELETE
    get_disease = client.get("/api/history/disease", headers=headers)
    assert get_disease.status_code == 200

    del_disease = client.delete("/api/history/disease", headers=headers)
    assert del_disease.status_code == 200

    # 3. Irrigation GET & DELETE
    get_irrig = client.get("/api/history/irrigation", headers=headers)
    assert get_irrig.status_code == 200

    del_irrig = client.delete("/api/history/irrigation", headers=headers)
    assert del_irrig.status_code == 200

    # 4. Crop Recommendation GET & DELETE
    get_crop = client.get("/api/history/crop-recommendation", headers=headers)
    assert get_crop.status_code == 200

    del_crop = client.delete("/api/history/crop-recommendation", headers=headers)
    assert del_crop.status_code == 200

    # 5. Chat DELETE
    del_chat = client.delete("/api/history/chat?conversation_id=conv_test_101", headers=headers)
    assert del_chat.status_code == 200
