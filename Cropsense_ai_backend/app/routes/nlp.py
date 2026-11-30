"""
CropSense AI — Multilingual NLP Routes
Handles farmer queries in English, Hindi, Kannada, and Marathi.
"""

import logging
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.nlp_service import process_query

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/nlp", tags=["Multilingual NLP"])

Language = Literal["en", "kn", "mr", "hi"]


class ChatHistoryItem(BaseModel):
    role: str = Field(..., description="Role: 'user', 'farmer', 'assistant', 'ai'")
    text: str = Field(..., max_length=2000, description="Message text")


class QueryRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000, description="Farmer's question")
    language: Language = Field("en", description="Language code: en=English, kn=Kannada, mr=Marathi, hi=Hindi")
    history: list[ChatHistoryItem] = Field(default_factory=list, description="Recent conversation history")


class QueryResponse(BaseModel):
    success: bool = True
    response: str
    intent: str
    language: str
    source: str


@router.post(
    "/query",
    response_model=QueryResponse,
    summary="Process a multilingual agricultural query",
    description=(
        "Accepts farmer queries in English (en), Hindi (hi), Kannada (kn), or Marathi (mr). "
        "Detects intent, generates a contextual agricultural response. "
        "If GOOGLE_AI_API_KEY is set, uses Gemini for richer responses; "
        "otherwise uses curated template responses."
    ),
    responses={
        422: {"description": "Invalid request (empty message or unsupported language)"},
        503: {"description": "NLP service temporarily unavailable"},
    },
)
async def query_nlp(request: QueryRequest) -> QueryResponse:
    """Process a multilingual agricultural query and return a helpful response."""
    try:
        history_dicts = [h.model_dump() for h in request.history] if request.history else []
        result = await process_query(request.message, request.language, history=history_dicts)
        return QueryResponse(**result)
    except Exception as exc:
        logger.error("NLP query processing error: %s", exc)
        raise HTTPException(
            status_code=503,
            detail="Agricultural assistant is temporarily unavailable. Please try again.",
        ) from exc

