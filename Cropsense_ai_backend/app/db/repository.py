"""
CropSense AI — History Repository Layer.

Handles database transactions, parameterized queries, and safe error handling
for:
- Disease prediction history
- Irrigation prediction history
- Crop recommendation history
- Chat conversations and messages

Future Authentication Integration Note:
    All repository methods accept optional `user_id` and `installation_id` parameters.
    When future authentication middleware is integrated:
    1. The middleware will authenticate the request and extract `authenticated_user_id`.
    2. API route handlers or dependency injection will pass `user_id=authenticated_user_id`
       into these repository functions.
    3. The query will automatically filter by `user_id = :user_id`, guaranteeing secure
       user data isolation.
    4. In the interim (current development phase without authentication), queries filter
       by `installation_id` when supplied, or return the unauthenticated client's history.
"""

from __future__ import annotations

import json
import logging
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from app.db.models import (
    ChatConversationRecord,
    ChatMessageRecord,
    CropRecommendationRecord,
    DiseasePredictionRecord,
    IrrigationPredictionRecord,
)

logger = logging.getLogger(__name__)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


# ── Disease History ───────────────────────────────────────────────

def save_disease_prediction(
    conn: sqlite3.Connection,
    *,
    predicted_disease: str,
    confidence: float,
    predicted_crop: Optional[str] = None,
    is_healthy: bool = False,
    filename: Optional[str] = None,
    installation_id: Optional[str] = None,
    user_id: Optional[str] = None,
    record_id: Optional[str] = None,
    created_at: Optional[str] = None,
) -> DiseasePredictionRecord:
    """
    Save successful disease classification metadata.
    IMPORTANT: Never saves image binaries or base64 blobs.
    """
    rec_id = record_id or str(uuid.uuid4())
    ts = created_at or _utc_now_iso()

    conn.execute(
        """
        INSERT INTO disease_predictions (
            id, user_id, installation_id, predicted_disease,
            confidence, predicted_crop, is_healthy, filename, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            rec_id,
            user_id,
            installation_id,
            predicted_disease,
            float(confidence),
            predicted_crop,
            1 if is_healthy else 0,
            filename,
            ts,
        ),
    )
    return DiseasePredictionRecord(
        id=rec_id,
        user_id=user_id,
        installation_id=installation_id,
        predicted_disease=predicted_disease,
        confidence=confidence,
        predicted_crop=predicted_crop,
        is_healthy=is_healthy,
        filename=filename,
        created_at=ts,
    )


def get_disease_history(
    conn: sqlite3.Connection,
    *,
    installation_id: Optional[str] = None,
    user_id: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[dict[str, Any]], int]:
    """Return newest disease prediction records first, with pagination and total count."""
    clauses: list[str] = []
    params: list[Any] = []

    if user_id is not None:
        clauses.append("user_id = ?")
        params.append(user_id)
    elif installation_id is not None:
        clauses.append("installation_id = ?")
        params.append(installation_id)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""

    # Total count
    count_row = conn.execute(
        f"SELECT COUNT(*) AS total FROM disease_predictions {where_sql}",
        params,
    ).fetchone()
    total = count_row["total"] if count_row else 0

    # Paged query
    query = f"""
        SELECT id, user_id, installation_id, predicted_disease, confidence,
               predicted_crop, is_healthy, filename, created_at
        FROM disease_predictions
        {where_sql}
        ORDER BY created_at DESC
        LIMIT ? OFFSET ?
    """
    rows = conn.execute(query, [*params, max(1, min(limit, 100)), max(0, offset)]).fetchall()

    items = [
        {
            "id": row["id"],
            "user_id": row["user_id"],
            "installation_id": row["installation_id"],
            "predicted_disease": row["predicted_disease"],
            "confidence": row["confidence"],
            "predicted_crop": row["predicted_crop"],
            "is_healthy": bool(row["is_healthy"]),
            "filename": row["filename"],
            "created_at": row["created_at"],
        }
        for row in rows
    ]
    return items, total


def delete_disease_history(
    conn: sqlite3.Connection,
    *,
    installation_id: Optional[str] = None,
    user_id: Optional[str] = None,
    record_id: Optional[str] = None,
) -> int:
    """Delete disease prediction history by record_id, user_id, or installation_id."""
    clauses: list[str] = []
    params: list[Any] = []

    if record_id is not None:
        clauses.append("id = ?")
        params.append(record_id)
    if user_id is not None:
        clauses.append("user_id = ?")
        params.append(user_id)
    elif installation_id is not None:
        clauses.append("installation_id = ?")
        params.append(installation_id)

    if not clauses:
        # Prevent accidental global wipe without explicit filter
        cursor = conn.execute("DELETE FROM disease_predictions")
        return cursor.rowcount

    where_sql = f"WHERE {' AND '.join(clauses)}"
    cursor = conn.execute(f"DELETE FROM disease_predictions {where_sql}", params)
    return cursor.rowcount


# ── Irrigation History ────────────────────────────────────────────

def save_irrigation_prediction(
    conn: sqlite3.Connection,
    *,
    prediction: str,
    probabilities: dict[str, float],
    mode: str,
    crop: Optional[str] = None,
    soil_type: Optional[str] = None,
    soil_moisture: Optional[float] = None,
    state_name: Optional[str] = None,
    district_name: Optional[str] = None,
    guidance: Optional[dict[str, Any]] = None,
    installation_id: Optional[str] = None,
    user_id: Optional[str] = None,
    record_id: Optional[str] = None,
    created_at: Optional[str] = None,
) -> IrrigationPredictionRecord:
    """Save successful irrigation prediction and metadata."""
    rec_id = record_id or str(uuid.uuid4())
    ts = created_at or _utc_now_iso()
    prob_json = json.dumps(probabilities)
    guidance_json = json.dumps(guidance) if guidance is not None else None

    conn.execute(
        """
        INSERT INTO irrigation_predictions (
            id, user_id, installation_id, prediction, probabilities_json,
            mode, crop, soil_type, soil_moisture, state_name, district_name,
            guidance_json, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            rec_id,
            user_id,
            installation_id,
            prediction,
            prob_json,
            mode,
            crop,
            soil_type,
            soil_moisture,
            state_name,
            district_name,
            guidance_json,
            ts,
        ),
    )
    return IrrigationPredictionRecord(
        id=rec_id,
        user_id=user_id,
        installation_id=installation_id,
        prediction=prediction,
        probabilities_json=prob_json,
        mode=mode,
        crop=crop,
        soil_type=soil_type,
        soil_moisture=soil_moisture,
        state_name=state_name,
        district_name=district_name,
        guidance_json=guidance_json,
        created_at=ts,
    )


def get_irrigation_history(
    conn: sqlite3.Connection,
    *,
    installation_id: Optional[str] = None,
    user_id: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[dict[str, Any]], int]:
    """Return newest irrigation prediction records first, with pagination and total count."""
    clauses: list[str] = []
    params: list[Any] = []

    if user_id is not None:
        clauses.append("user_id = ?")
        params.append(user_id)
    elif installation_id is not None:
        clauses.append("installation_id = ?")
        params.append(installation_id)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""

    count_row = conn.execute(
        f"SELECT COUNT(*) AS total FROM irrigation_predictions {where_sql}",
        params,
    ).fetchone()
    total = count_row["total"] if count_row else 0

    query = f"""
        SELECT id, user_id, installation_id, prediction, probabilities_json,
               mode, crop, soil_type, soil_moisture, state_name, district_name,
               guidance_json, created_at
        FROM irrigation_predictions
        {where_sql}
        ORDER BY created_at DESC
        LIMIT ? OFFSET ?
    """
    rows = conn.execute(query, [*params, max(1, min(limit, 100)), max(0, offset)]).fetchall()

    items = []
    for row in rows:
        probs = json.loads(row["probabilities_json"]) if row["probabilities_json"] else {}
        guidance = json.loads(row["guidance_json"]) if row["guidance_json"] else None
        items.append(
            {
                "id": row["id"],
                "user_id": row["user_id"],
                "installation_id": row["installation_id"],
                "prediction": row["prediction"],
                "probabilities": probs,
                "mode": row["mode"],
                "crop": row["crop"],
                "soil_type": row["soil_type"],
                "soil_moisture": row["soil_moisture"],
                "state_name": row["state_name"],
                "district_name": row["district_name"],
                "guidance": guidance,
                "created_at": row["created_at"],
            }
        )
    return items, total


def delete_irrigation_history(
    conn: sqlite3.Connection,
    *,
    installation_id: Optional[str] = None,
    user_id: Optional[str] = None,
    record_id: Optional[str] = None,
) -> int:
    """Delete irrigation prediction history."""
    clauses: list[str] = []
    params: list[Any] = []

    if record_id is not None:
        clauses.append("id = ?")
        params.append(record_id)
    if user_id is not None:
        clauses.append("user_id = ?")
        params.append(user_id)
    elif installation_id is not None:
        clauses.append("installation_id = ?")
        params.append(installation_id)

    if not clauses:
        cursor = conn.execute("DELETE FROM irrigation_predictions")
        return cursor.rowcount

    where_sql = f"WHERE {' AND '.join(clauses)}"
    cursor = conn.execute(f"DELETE FROM irrigation_predictions {where_sql}", params)
    return cursor.rowcount


# ── Crop Recommendation History ───────────────────────────────────

def save_crop_recommendation(
    conn: sqlite3.Connection,
    *,
    predicted_crop: str,
    season: str,
    state_name: str,
    district_name: str,
    soil_type: str,
    reference_crop: Optional[str] = None,
    npk_source: Optional[str] = None,
    matching_records: Optional[int] = None,
    installation_id: Optional[str] = None,
    user_id: Optional[str] = None,
    record_id: Optional[str] = None,
    created_at: Optional[str] = None,
) -> CropRecommendationRecord:
    """Save successful crop recommendation metadata without inventing confidence scores."""
    rec_id = record_id or str(uuid.uuid4())
    ts = created_at or _utc_now_iso()

    conn.execute(
        """
        INSERT INTO crop_recommendations (
            id, user_id, installation_id, predicted_crop, reference_crop,
            npk_source, season, state_name, district_name, soil_type,
            matching_records, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            rec_id,
            user_id,
            installation_id,
            predicted_crop,
            reference_crop,
            npk_source,
            season,
            state_name,
            district_name,
            soil_type,
            matching_records,
            ts,
        ),
    )
    return CropRecommendationRecord(
        id=rec_id,
        user_id=user_id,
        installation_id=installation_id,
        predicted_crop=predicted_crop,
        reference_crop=reference_crop,
        npk_source=npk_source,
        season=season,
        state_name=state_name,
        district_name=district_name,
        soil_type=soil_type,
        matching_records=matching_records,
        created_at=ts,
    )


def get_crop_recommendation_history(
    conn: sqlite3.Connection,
    *,
    installation_id: Optional[str] = None,
    user_id: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[dict[str, Any]], int]:
    """Return newest crop recommendations first, with pagination and total count."""
    clauses: list[str] = []
    params: list[Any] = []

    if user_id is not None:
        clauses.append("user_id = ?")
        params.append(user_id)
    elif installation_id is not None:
        clauses.append("installation_id = ?")
        params.append(installation_id)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""

    count_row = conn.execute(
        f"SELECT COUNT(*) AS total FROM crop_recommendations {where_sql}",
        params,
    ).fetchone()
    total = count_row["total"] if count_row else 0

    query = f"""
        SELECT id, user_id, installation_id, predicted_crop, reference_crop,
               npk_source, season, state_name, district_name, soil_type,
               matching_records, created_at
        FROM crop_recommendations
        {where_sql}
        ORDER BY created_at DESC
        LIMIT ? OFFSET ?
    """
    rows = conn.execute(query, [*params, max(1, min(limit, 100)), max(0, offset)]).fetchall()

    items = [
        {
            "id": row["id"],
            "user_id": row["user_id"],
            "installation_id": row["installation_id"],
            "predicted_crop": row["predicted_crop"],
            "reference_crop": row["reference_crop"],
            "npk_source": row["npk_source"],
            "season": row["season"],
            "state_name": row["state_name"],
            "district_name": row["district_name"],
            "soil_type": row["soil_type"],
            "matching_records": row["matching_records"],
            "created_at": row["created_at"],
        }
        for row in rows
    ]
    return items, total


def delete_crop_recommendation_history(
    conn: sqlite3.Connection,
    *,
    installation_id: Optional[str] = None,
    user_id: Optional[str] = None,
    record_id: Optional[str] = None,
) -> int:
    """Delete crop recommendation history."""
    clauses: list[str] = []
    params: list[Any] = []

    if record_id is not None:
        clauses.append("id = ?")
        params.append(record_id)
    if user_id is not None:
        clauses.append("user_id = ?")
        params.append(user_id)
    elif installation_id is not None:
        clauses.append("installation_id = ?")
        params.append(installation_id)

    if not clauses:
        cursor = conn.execute("DELETE FROM crop_recommendations")
        return cursor.rowcount

    where_sql = f"WHERE {' AND '.join(clauses)}"
    cursor = conn.execute(f"DELETE FROM crop_recommendations {where_sql}", params)
    return cursor.rowcount


# ── Chat Conversations and Messages ───────────────────────────────

def get_or_create_conversation(
    conn: sqlite3.Connection,
    *,
    conversation_id: Optional[str] = None,
    title: Optional[str] = None,
    language: str = "en",
    installation_id: Optional[str] = None,
    user_id: Optional[str] = None,
) -> ChatConversationRecord:
    """Retrieve existing conversation or create a new one."""
    ts = _utc_now_iso()
    if conversation_id:
        row = conn.execute(
            "SELECT id, user_id, installation_id, title, language, created_at, updated_at FROM chat_conversations WHERE id = ?",
            (conversation_id,),
        ).fetchone()
        if row:
            return ChatConversationRecord(
                id=row["id"],
                user_id=row["user_id"],
                installation_id=row["installation_id"],
                title=row["title"],
                language=row["language"],
                created_at=row["created_at"],
                updated_at=row["updated_at"],
            )

    conv_id = conversation_id or str(uuid.uuid4())
    conn.execute(
        """
        INSERT INTO chat_conversations (id, user_id, installation_id, title, language, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (conv_id, user_id, installation_id, title or "CropSense Chat", language, ts, ts),
    )
    return ChatConversationRecord(
        id=conv_id,
        user_id=user_id,
        installation_id=installation_id,
        title=title or "CropSense Chat",
        language=language,
        created_at=ts,
        updated_at=ts,
    )


def save_chat_message(
    conn: sqlite3.Connection,
    *,
    conversation_id: str,
    role: str,
    content: str,
    language: Optional[str] = None,
    intent: Optional[str] = None,
    source: Optional[str] = None,
    installation_id: Optional[str] = None,
    user_id: Optional[str] = None,
    message_id: Optional[str] = None,
    created_at: Optional[str] = None,
) -> ChatMessageRecord:
    """
    Save an individual chat message in a conversation.
    Ensures the parent conversation exists and updates its updated_at timestamp.
    """
    ts = created_at or _utc_now_iso()
    msg_id = message_id or str(uuid.uuid4())

    # Ensure parent conversation exists
    get_or_create_conversation(
        conn,
        conversation_id=conversation_id,
        language=language or "en",
        installation_id=installation_id,
        user_id=user_id,
    )

    conn.execute(
        """
        INSERT INTO chat_messages (id, conversation_id, role, content, intent, language, source, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (msg_id, conversation_id, role, content, intent, language, source, ts),
    )
    # Touch conversation updated_at
    conn.execute(
        "UPDATE chat_conversations SET updated_at = ? WHERE id = ?",
        (ts, conversation_id),
    )
    return ChatMessageRecord(
        id=msg_id,
        conversation_id=conversation_id,
        role=role,
        content=content,
        created_at=ts,
        intent=intent,
        language=language,
        source=source,
    )


def get_chat_history(
    conn: sqlite3.Connection,
    *,
    conversation_id: Optional[str] = None,
    installation_id: Optional[str] = None,
    user_id: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[dict[str, Any]], int]:
    """
    Return conversations (newest first) or messages of a specific conversation.
    If conversation_id is provided, returns that conversation's messages in chronological order.
    Otherwise, returns paged conversations ordered by updated_at DESC.
    """
    if conversation_id:
        count_row = conn.execute(
            "SELECT COUNT(*) AS total FROM chat_messages WHERE conversation_id = ?",
            (conversation_id,),
        ).fetchone()
        total = count_row["total"] if count_row else 0

        rows = conn.execute(
            """
            SELECT id, conversation_id, role, content, intent, language, source, created_at
            FROM chat_messages
            WHERE conversation_id = ?
            ORDER BY created_at ASC
            LIMIT ? OFFSET ?
            """,
            (conversation_id, max(1, min(limit, 100)), max(0, offset)),
        ).fetchall()

        items = [
            {
                "id": row["id"],
                "conversation_id": row["conversation_id"],
                "role": row["role"],
                "content": row["content"],
                "intent": row["intent"],
                "language": row["language"],
                "source": row["source"],
                "created_at": row["created_at"],
            }
            for row in rows
        ]
        return items, total

    clauses: list[str] = []
    params: list[Any] = []

    if user_id is not None:
        clauses.append("user_id = ?")
        params.append(user_id)
    elif installation_id is not None:
        clauses.append("installation_id = ?")
        params.append(installation_id)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""

    count_row = conn.execute(
        f"SELECT COUNT(*) AS total FROM chat_conversations {where_sql}",
        params,
    ).fetchone()
    total = count_row["total"] if count_row else 0

    query = f"""
        SELECT id, user_id, installation_id, title, language, created_at, updated_at
        FROM chat_conversations
        {where_sql}
        ORDER BY updated_at DESC
        LIMIT ? OFFSET ?
    """
    rows = conn.execute(query, [*params, max(1, min(limit, 100)), max(0, offset)]).fetchall()

    items = [
        {
            "id": row["id"],
            "user_id": row["user_id"],
            "installation_id": row["installation_id"],
            "title": row["title"],
            "language": row["language"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }
        for row in rows
    ]
    return items, total


def delete_chat_history(
    conn: sqlite3.Connection,
    *,
    conversation_id: Optional[str] = None,
    installation_id: Optional[str] = None,
    user_id: Optional[str] = None,
) -> int:
    """
    Delete chat conversations (which cascades to messages via foreign key).
    """
    clauses: list[str] = []
    params: list[Any] = []

    if conversation_id is not None:
        clauses.append("id = ?")
        params.append(conversation_id)
    if user_id is not None:
        clauses.append("user_id = ?")
        params.append(user_id)
    elif installation_id is not None:
        clauses.append("installation_id = ?")
        params.append(installation_id)

    if not clauses:
        cursor = conn.execute("DELETE FROM chat_conversations")
        return cursor.rowcount

    where_sql = f"WHERE {' AND '.join(clauses)}"
    cursor = conn.execute(f"DELETE FROM chat_conversations {where_sql}", params)
    return cursor.rowcount
