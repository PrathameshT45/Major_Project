"""
CropSense AI — History API Router.

Exposes endpoints following existing project conventions:
- GET    /api/history/disease
- DELETE /api/history/disease
- GET    /api/history/irrigation
- DELETE /api/history/irrigation
- GET    /api/history/crop-recommendation
- DELETE /api/history/crop-recommendation
- GET    /api/history/chat
- POST   /api/history/chat
- DELETE /api/history/chat

Security / Authentication Architecture Note:
    - User authentication is being implemented separately by another group member.
    - No authentication middleware currently exists in this repository.
    - Current development status: History endpoints accept optional `X-Installation-Id`
      and `X-User-Id` request headers (or query parameters) to support client-scoped
      queries during development.
    - LIMITATION: `installation_id` is an unauthenticated client grouping key, not a
      verified identity. In the current development environment, these endpoints do NOT
      guarantee cryptographic multi-user data isolation.
    - FUTURE INTEGRATION: Once authentication middleware is provided, it will inject
      an authenticated `user_id` into `request.state.user_id` or a FastAPI `Depends()`.
      The routes will then automatically filter all operations by that verified `user_id`,
      preventing any cross-user data leakage.
"""

from __future__ import annotations

import logging
import sqlite3
from typing import Any, Literal, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from pydantic import BaseModel, Field

from app.db.database import get_db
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
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/history", tags=["History & Persistence"])


# ── Schemas ───────────────────────────────────────────────────────

class BaseHistoryResponse(BaseModel):
    success: bool = True
    total: int
    limit: int
    offset: int


class DeleteHistoryResponse(BaseModel):
    success: bool = True
    deleted_count: int
    message: str


# Disease Schemas
class DiseaseHistoryItem(BaseModel):
    id: str
    user_id: Optional[str] = None
    installation_id: Optional[str] = None
    predicted_disease: str
    confidence: float
    predicted_crop: Optional[str] = None
    is_healthy: bool
    filename: Optional[str] = None
    created_at: str


class DiseaseHistoryResponse(BaseHistoryResponse):
    items: list[DiseaseHistoryItem]


# Irrigation Schemas
class IrrigationHistoryItem(BaseModel):
    id: str
    user_id: Optional[str] = None
    installation_id: Optional[str] = None
    prediction: str
    probabilities: dict[str, float]
    mode: str
    crop: Optional[str] = None
    soil_type: Optional[str] = None
    soil_moisture: Optional[float] = None
    state_name: Optional[str] = None
    district_name: Optional[str] = None
    guidance: Optional[dict[str, Any]] = None
    created_at: str


class IrrigationHistoryResponse(BaseHistoryResponse):
    items: list[IrrigationHistoryItem]


# Crop Recommendation Schemas
class CropRecommendationHistoryItem(BaseModel):
    id: str
    user_id: Optional[str] = None
    installation_id: Optional[str] = None
    predicted_crop: str
    reference_crop: Optional[str] = None
    npk_source: Optional[str] = None
    season: str
    state_name: str
    district_name: str
    soil_type: str
    matching_records: Optional[int] = None
    created_at: str


class CropRecommendationHistoryResponse(BaseHistoryResponse):
    items: list[CropRecommendationHistoryItem]


# Chat History Schemas
class SaveChatMessageRequest(BaseModel):
    conversation_id: str = Field(..., min_length=1, description="Chat conversation UUID or ID")
    role: Literal["user", "farmer", "assistant", "ai"] = Field(..., description="Message author role")
    content: str = Field(..., min_length=1, max_length=5000, description="Message content")
    language: Optional[str] = Field(default="en", description="Language code")
    intent: Optional[str] = Field(default=None, description="Classified intent")
    source: Optional[str] = Field(default=None, description="Response source")


class ChatMessageItem(BaseModel):
    id: str
    conversation_id: str
    role: str
    content: str
    intent: Optional[str] = None
    language: Optional[str] = None
    source: Optional[str] = None
    created_at: str


class ChatConversationItem(BaseModel):
    id: str
    user_id: Optional[str] = None
    installation_id: Optional[str] = None
    title: Optional[str] = None
    language: str
    created_at: str
    updated_at: str


class ChatHistoryResponse(BaseHistoryResponse):
    conversations: Optional[list[ChatConversationItem]] = None
    messages: Optional[list[ChatMessageItem]] = None


# ── Disease History Endpoints ─────────────────────────────────────

@router.get(
    "/disease",
    response_model=DiseaseHistoryResponse,
    summary="Get disease prediction history",
    description=(
        "Retrieve past successful plant disease classifications in newest-first order. "
        "Contains metadata only (no image binaries). Supports pagination via limit and offset."
    ),
)
async def get_disease_predictions(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    x_installation_id: Optional[str] = Header(default=None, alias="X-Installation-Id"),
    x_user_id: Optional[str] = Header(default=None, alias="X-User-Id"),
    db: sqlite3.Connection = Depends(get_db),
) -> DiseaseHistoryResponse:
    items, total = get_disease_history(
        db,
        installation_id=x_installation_id,
        user_id=x_user_id,
        limit=limit,
        offset=offset,
    )
    return DiseaseHistoryResponse(
        success=True,
        total=total,
        limit=limit,
        offset=offset,
        items=[DiseaseHistoryItem(**item) for item in items],
    )


@router.delete(
    "/disease",
    response_model=DeleteHistoryResponse,
    summary="Delete disease prediction history",
    description="Delete disease prediction history records for the current user or installation.",
)
async def delete_disease_predictions(
    record_id: Optional[str] = Query(default=None, description="Specific record ID to delete"),
    x_installation_id: Optional[str] = Header(default=None, alias="X-Installation-Id"),
    x_user_id: Optional[str] = Header(default=None, alias="X-User-Id"),
    db: sqlite3.Connection = Depends(get_db),
) -> DeleteHistoryResponse:
    deleted = delete_disease_history(
        db,
        installation_id=x_installation_id,
        user_id=x_user_id,
        record_id=record_id,
    )
    return DeleteHistoryResponse(
        success=True,
        deleted_count=deleted,
        message=f"Deleted {deleted} disease prediction record(s).",
    )


# ── Irrigation History Endpoints ──────────────────────────────────

@router.get(
    "/irrigation",
    response_model=IrrigationHistoryResponse,
    summary="Get irrigation prediction history",
    description="Retrieve past irrigation predictions in newest-first order with High/Medium/Low classifications.",
)
async def get_irrigation_predictions(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    x_installation_id: Optional[str] = Header(default=None, alias="X-Installation-Id"),
    x_user_id: Optional[str] = Header(default=None, alias="X-User-Id"),
    db: sqlite3.Connection = Depends(get_db),
) -> IrrigationHistoryResponse:
    items, total = get_irrigation_history(
        db,
        installation_id=x_installation_id,
        user_id=x_user_id,
        limit=limit,
        offset=offset,
    )
    return IrrigationHistoryResponse(
        success=True,
        total=total,
        limit=limit,
        offset=offset,
        items=[IrrigationHistoryItem(**item) for item in items],
    )


@router.delete(
    "/irrigation",
    response_model=DeleteHistoryResponse,
    summary="Delete irrigation prediction history",
    description="Delete irrigation prediction history records.",
)
async def delete_irrigation_predictions(
    record_id: Optional[str] = Query(default=None, description="Specific record ID to delete"),
    x_installation_id: Optional[str] = Header(default=None, alias="X-Installation-Id"),
    x_user_id: Optional[str] = Header(default=None, alias="X-User-Id"),
    db: sqlite3.Connection = Depends(get_db),
) -> DeleteHistoryResponse:
    deleted = delete_irrigation_history(
        db,
        installation_id=x_installation_id,
        user_id=x_user_id,
        record_id=record_id,
    )
    return DeleteHistoryResponse(
        success=True,
        deleted_count=deleted,
        message=f"Deleted {deleted} irrigation prediction record(s).",
    )


# ── Crop Recommendation History Endpoints ─────────────────────────

@router.get(
    "/crop-recommendation",
    response_model=CropRecommendationHistoryResponse,
    summary="Get crop recommendation history",
    description="Retrieve past crop recommendations in newest-first order with location and season metadata.",
)
async def get_crop_recommendations(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    x_installation_id: Optional[str] = Header(default=None, alias="X-Installation-Id"),
    x_user_id: Optional[str] = Header(default=None, alias="X-User-Id"),
    db: sqlite3.Connection = Depends(get_db),
) -> CropRecommendationHistoryResponse:
    items, total = get_crop_recommendation_history(
        db,
        installation_id=x_installation_id,
        user_id=x_user_id,
        limit=limit,
        offset=offset,
    )
    return CropRecommendationHistoryResponse(
        success=True,
        total=total,
        limit=limit,
        offset=offset,
        items=[CropRecommendationHistoryItem(**item) for item in items],
    )


@router.delete(
    "/crop-recommendation",
    response_model=DeleteHistoryResponse,
    summary="Delete crop recommendation history",
    description="Delete crop recommendation history records.",
)
async def delete_crop_recommendations(
    record_id: Optional[str] = Query(default=None, description="Specific record ID to delete"),
    x_installation_id: Optional[str] = Header(default=None, alias="X-Installation-Id"),
    x_user_id: Optional[str] = Header(default=None, alias="X-User-Id"),
    db: sqlite3.Connection = Depends(get_db),
) -> DeleteHistoryResponse:
    deleted = delete_crop_recommendation_history(
        db,
        installation_id=x_installation_id,
        user_id=x_user_id,
        record_id=record_id,
    )
    return DeleteHistoryResponse(
        success=True,
        deleted_count=deleted,
        message=f"Deleted {deleted} crop recommendation record(s).",
    )


# ── Chat History Endpoints ────────────────────────────────────────

@router.get(
    "/chat",
    response_model=ChatHistoryResponse,
    summary="Get chat history",
    description=(
        "If conversation_id is supplied, returns all messages for that conversation "
        "in chronological order. Otherwise, returns a list of recent conversations."
    ),
)
async def get_chat_records(
    conversation_id: Optional[str] = Query(default=None, description="Optional conversation ID to fetch messages for"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    x_installation_id: Optional[str] = Header(default=None, alias="X-Installation-Id"),
    x_user_id: Optional[str] = Header(default=None, alias="X-User-Id"),
    db: sqlite3.Connection = Depends(get_db),
) -> ChatHistoryResponse:
    items, total = get_chat_history(
        db,
        conversation_id=conversation_id,
        installation_id=x_installation_id,
        user_id=x_user_id,
        limit=limit,
        offset=offset,
    )
    if conversation_id:
        return ChatHistoryResponse(
            success=True,
            total=total,
            limit=limit,
            offset=offset,
            messages=[ChatMessageItem(**item) for item in items],
            conversations=None,
        )
    return ChatHistoryResponse(
        success=True,
        total=total,
        limit=limit,
        offset=offset,
        conversations=[ChatConversationItem(**item) for item in items],
        messages=None,
    )


@router.post(
    "/chat",
    response_model=ChatMessageItem,
    status_code=status.HTTP_201_CREATED,
    summary="Save a chat message",
    description="Append a user or assistant message to an existing or new chat conversation.",
)
async def post_chat_record(
    payload: SaveChatMessageRequest,
    x_installation_id: Optional[str] = Header(default=None, alias="X-Installation-Id"),
    x_user_id: Optional[str] = Header(default=None, alias="X-User-Id"),
    db: sqlite3.Connection = Depends(get_db),
) -> ChatMessageItem:
    record = save_chat_message(
        db,
        conversation_id=payload.conversation_id,
        role=payload.role,
        content=payload.content,
        language=payload.language,
        intent=payload.intent,
        source=payload.source,
        installation_id=x_installation_id,
        user_id=x_user_id,
    )
    return ChatMessageItem(
        id=record.id,
        conversation_id=record.conversation_id,
        role=record.role,
        content=record.content,
        intent=record.intent,
        language=record.language,
        source=record.source,
        created_at=record.created_at,
    )


@router.delete(
    "/chat",
    response_model=DeleteHistoryResponse,
    summary="Delete chat history",
    description="Delete chat conversations and associated messages.",
)
async def delete_chat_records(
    conversation_id: Optional[str] = Query(default=None, description="Optional conversation ID to delete"),
    x_installation_id: Optional[str] = Header(default=None, alias="X-Installation-Id"),
    x_user_id: Optional[str] = Header(default=None, alias="X-User-Id"),
    db: sqlite3.Connection = Depends(get_db),
) -> DeleteHistoryResponse:
    deleted = delete_chat_history(
        db,
        conversation_id=conversation_id,
        installation_id=x_installation_id,
        user_id=x_user_id,
    )
    return DeleteHistoryResponse(
        success=True,
        deleted_count=deleted,
        message=f"Deleted {deleted} chat conversation(s).",
    )
