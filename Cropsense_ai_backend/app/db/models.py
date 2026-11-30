"""
CropSense AI — SQLite Database Models & Schema Definitions.

Stores metadata only for:
- Disease prediction history (no image binaries / BLOBs)
- Irrigation prediction history
- Crop recommendation history
- Chat conversations and messages

Security / Authentication Architecture Note:
    - User accounts, sessions, and password reset tokens are stored in dedicated auth tables.
    - `installation_id` remains an unauthenticated grouping key for local/single-tenant use.
      It MUST NOT be treated as secure authentication or user isolation.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


EXPECTED_TABLES: tuple[str, ...] = (
    "users",
    "auth_sessions",
    "password_reset_tokens",
    "reminders",
    "disease_predictions",
    "irrigation_predictions",
    "crop_recommendations",
    "chat_conversations",
    "chat_messages",
)

SCHEMA_STATEMENTS: tuple[str, ...] = (
    # 1. Authentication
    """
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        email TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS auth_sessions (
        token_hash TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        created_at TEXT NOT NULL,
        expires_at TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_auth_sessions_user ON auth_sessions (user_id, expires_at DESC)",
    "CREATE INDEX IF NOT EXISTS idx_auth_sessions_expiry ON auth_sessions (expires_at)",
    """
    CREATE TABLE IF NOT EXISTS password_reset_tokens (
        token_hash TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        created_at TEXT NOT NULL,
        expires_at TEXT NOT NULL,
        used_at TEXT,
        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_password_reset_user ON password_reset_tokens (user_id, created_at DESC)",
    "CREATE INDEX IF NOT EXISTS idx_password_reset_expiry ON password_reset_tokens (expires_at)",

    # 2. Farm reminders
    """
    CREATE TABLE IF NOT EXISTS reminders (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        title TEXT NOT NULL,
        notes TEXT,
        due_at TEXT NOT NULL,
        completed INTEGER NOT NULL DEFAULT 0,
        completed_at TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_reminders_user_due ON reminders (user_id, completed, due_at ASC)",
    "CREATE INDEX IF NOT EXISTS idx_reminders_user_updated ON reminders (user_id, updated_at DESC)",

    # 3. Disease prediction metadata only (never store image binaries)
    """
    CREATE TABLE IF NOT EXISTS disease_predictions (
        id TEXT PRIMARY KEY,
        user_id TEXT,
        installation_id TEXT,
        predicted_disease TEXT NOT NULL,
        confidence REAL NOT NULL,
        predicted_crop TEXT,
        is_healthy INTEGER NOT NULL DEFAULT 0,
        filename TEXT,
        created_at TEXT NOT NULL
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_disease_predictions_created_at ON disease_predictions (created_at DESC)",
    "CREATE INDEX IF NOT EXISTS idx_disease_predictions_installation ON disease_predictions (installation_id, created_at DESC)",
    "CREATE INDEX IF NOT EXISTS idx_disease_predictions_user ON disease_predictions (user_id, created_at DESC)",

    # 3. Irrigation prediction history
    """
    CREATE TABLE IF NOT EXISTS irrigation_predictions (
        id TEXT PRIMARY KEY,
        user_id TEXT,
        installation_id TEXT,
        prediction TEXT NOT NULL CHECK (prediction IN ('High', 'Medium', 'Low')),
        probabilities_json TEXT NOT NULL,
        mode TEXT NOT NULL CHECK (mode IN ('direct', 'weather')),
        crop TEXT,
        soil_type TEXT,
        soil_moisture REAL,
        state_name TEXT,
        district_name TEXT,
        guidance_json TEXT,
        created_at TEXT NOT NULL
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_irrigation_predictions_created_at ON irrigation_predictions (created_at DESC)",
    "CREATE INDEX IF NOT EXISTS idx_irrigation_predictions_installation ON irrigation_predictions (installation_id, created_at DESC)",
    "CREATE INDEX IF NOT EXISTS idx_irrigation_predictions_user ON irrigation_predictions (user_id, created_at DESC)",

    # 4. Crop recommendation history
    """
    CREATE TABLE IF NOT EXISTS crop_recommendations (
        id TEXT PRIMARY KEY,
        user_id TEXT,
        installation_id TEXT,
        predicted_crop TEXT NOT NULL,
        reference_crop TEXT,
        npk_source TEXT,
        season TEXT NOT NULL,
        state_name TEXT NOT NULL,
        district_name TEXT NOT NULL,
        soil_type TEXT NOT NULL,
        matching_records INTEGER,
        created_at TEXT NOT NULL
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_crop_recommendations_created_at ON crop_recommendations (created_at DESC)",
    "CREATE INDEX IF NOT EXISTS idx_crop_recommendations_installation ON crop_recommendations (installation_id, created_at DESC)",
    "CREATE INDEX IF NOT EXISTS idx_crop_recommendations_user ON crop_recommendations (user_id, created_at DESC)",

    # 5. Chat conversations
    """
    CREATE TABLE IF NOT EXISTS chat_conversations (
        id TEXT PRIMARY KEY,
        user_id TEXT,
        installation_id TEXT,
        title TEXT,
        language TEXT NOT NULL DEFAULT 'en',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_chat_conversations_updated_at ON chat_conversations (updated_at DESC)",
    "CREATE INDEX IF NOT EXISTS idx_chat_conversations_installation ON chat_conversations (installation_id, updated_at DESC)",
    "CREATE INDEX IF NOT EXISTS idx_chat_conversations_user ON chat_conversations (user_id, updated_at DESC)",

    # 6. Chat messages
    """
    CREATE TABLE IF NOT EXISTS chat_messages (
        id TEXT PRIMARY KEY,
        conversation_id TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        intent TEXT,
        language TEXT,
        source TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (conversation_id) REFERENCES chat_conversations (id) ON DELETE CASCADE
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_chat_messages_conversation ON chat_messages (conversation_id, created_at ASC)",
)

# Migration statements to ensure existing databases receive the user_id column safely
MIGRATION_STATEMENTS: tuple[str, ...] = (
    "ALTER TABLE disease_predictions ADD COLUMN user_id TEXT;",
    "ALTER TABLE irrigation_predictions ADD COLUMN user_id TEXT;",
    "ALTER TABLE crop_recommendations ADD COLUMN user_id TEXT;",
    "ALTER TABLE chat_conversations ADD COLUMN user_id TEXT;",
)


@dataclass(frozen=True)
class DiseasePredictionRecord:
    """Metadata-only record of a plant disease classification."""

    id: str
    predicted_disease: str
    confidence: float
    created_at: str
    is_healthy: bool = False
    predicted_crop: Optional[str] = None
    filename: Optional[str] = None
    installation_id: Optional[str] = None
    user_id: Optional[str] = None


@dataclass(frozen=True)
class IrrigationPredictionRecord:
    """Metadata record of an irrigation requirement prediction."""

    id: str
    prediction: str
    probabilities_json: str
    mode: str
    created_at: str
    crop: Optional[str] = None
    soil_type: Optional[str] = None
    soil_moisture: Optional[float] = None
    state_name: Optional[str] = None
    district_name: Optional[str] = None
    guidance_json: Optional[str] = None
    installation_id: Optional[str] = None
    user_id: Optional[str] = None


@dataclass(frozen=True)
class CropRecommendationRecord:
    """Metadata record of a crop recommendation prediction."""

    id: str
    predicted_crop: str
    season: str
    state_name: str
    district_name: str
    soil_type: str
    created_at: str
    reference_crop: Optional[str] = None
    npk_source: Optional[str] = None
    matching_records: Optional[int] = None
    installation_id: Optional[str] = None
    user_id: Optional[str] = None


@dataclass(frozen=True)
class ChatConversationRecord:
    """Metadata record of an assistant chat conversation."""

    id: str
    language: str
    created_at: str
    updated_at: str
    title: Optional[str] = None
    installation_id: Optional[str] = None
    user_id: Optional[str] = None


@dataclass(frozen=True)
class ChatMessageRecord:
    """Record of an individual message in an assistant conversation."""

    id: str
    conversation_id: str
    role: str
    content: str
    created_at: str
    intent: Optional[str] = None
    language: Optional[str] = None
    source: Optional[str] = None
