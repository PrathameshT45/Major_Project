from __future__ import annotations

import secrets
import sqlite3
from datetime import datetime, timezone
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.db.database import get_db
from app.routes.auth import current_user

router = APIRouter(prefix="/api/reminders", tags=["Reminders"])


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat()


class ReminderBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)


class ReminderCreate(ReminderBase):
    title: str = Field(min_length=1, max_length=120)
    notes: Optional[str] = Field(default=None, max_length=1000)
    due_at: datetime

    @field_validator("title")
    @classmethod
    def title_required(cls, value: str) -> str:
        if not value:
            raise ValueError("Reminder title is required.")
        return value

    @field_validator("notes")
    @classmethod
    def empty_notes_as_none(cls, value: Optional[str]) -> Optional[str]:
        return value or None

    @field_validator("due_at")
    @classmethod
    def timezone_required(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Reminder date and time must include a timezone.")
        return value.astimezone(timezone.utc)


class ReminderUpdate(ReminderBase):
    title: Optional[str] = Field(default=None, min_length=1, max_length=120)
    notes: Optional[str] = Field(default=None, max_length=1000)
    due_at: Optional[datetime] = None
    completed: Optional[bool] = None

    @field_validator("title")
    @classmethod
    def title_required(cls, value: Optional[str]) -> Optional[str]:
        if value is None or not value:
            raise ValueError("Reminder title is required.")
        return value

    @field_validator("due_at")
    @classmethod
    def timezone_required(cls, value: Optional[datetime]) -> Optional[datetime]:
        if value is None:
            raise ValueError("Reminder date and time are required.")
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Reminder date and time must include a timezone.")
        return value.astimezone(timezone.utc)

    @field_validator("completed")
    @classmethod
    def completion_required(cls, value: Optional[bool]) -> Optional[bool]:
        if value is None:
            raise ValueError("Completion status is required.")
        return value


class ReminderResponse(BaseModel):
    id: str
    title: str
    notes: Optional[str]
    due_at: datetime
    completed: bool
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime


class ReminderListResponse(BaseModel):
    reminders: list[ReminderResponse]


def _payload(row: sqlite3.Row) -> ReminderResponse:
    return ReminderResponse(
        id=row["id"],
        title=row["title"],
        notes=row["notes"],
        due_at=datetime.fromisoformat(row["due_at"]),
        completed=bool(row["completed"]),
        completed_at=datetime.fromisoformat(row["completed_at"]) if row["completed_at"] else None,
        created_at=datetime.fromisoformat(row["created_at"]),
        updated_at=datetime.fromisoformat(row["updated_at"]),
    )


def _owned_reminder(db: sqlite3.Connection, user_id: str, reminder_id: str) -> sqlite3.Row:
    row = db.execute(
        "SELECT * FROM reminders WHERE id = ? AND user_id = ?",
        (reminder_id, user_id),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reminder not found.")
    return row


@router.get("", response_model=ReminderListResponse)
def list_reminders(
    user: Annotated[sqlite3.Row, Depends(current_user)],
    db: Annotated[sqlite3.Connection, Depends(get_db)],
) -> ReminderListResponse:
    rows = db.execute(
        """
        SELECT * FROM reminders
        WHERE user_id = ?
        ORDER BY completed ASC, due_at ASC, created_at DESC
        LIMIT 200
        """,
        (user["id"],),
    ).fetchall()
    return ReminderListResponse(reminders=[_payload(row) for row in rows])


@router.post("", response_model=ReminderResponse, status_code=status.HTTP_201_CREATED)
def create_reminder(
    payload: ReminderCreate,
    user: Annotated[sqlite3.Row, Depends(current_user)],
    db: Annotated[sqlite3.Connection, Depends(get_db)],
) -> ReminderResponse:
    reminder_id = secrets.token_urlsafe(18)
    now = _iso(_now())
    db.execute(
        """
        INSERT INTO reminders (
            id, user_id, title, notes, due_at, completed, completed_at, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, 0, NULL, ?, ?)
        """,
        (reminder_id, user["id"], payload.title, payload.notes, _iso(payload.due_at), now, now),
    )
    return _payload(_owned_reminder(db, user["id"], reminder_id))


@router.patch("/{reminder_id}", response_model=ReminderResponse)
def update_reminder(
    reminder_id: str,
    payload: ReminderUpdate,
    user: Annotated[sqlite3.Row, Depends(current_user)],
    db: Annotated[sqlite3.Connection, Depends(get_db)],
) -> ReminderResponse:
    _owned_reminder(db, user["id"], reminder_id)
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        return _payload(_owned_reminder(db, user["id"], reminder_id))

    values: list[object] = []
    assignments: list[str] = []
    for field in ("title", "notes", "due_at"):
        if field in updates:
            value = updates[field]
            if field == "due_at" and value is not None:
                value = _iso(value)
            assignments.append(f"{field} = ?")
            values.append(value)

    if "completed" in updates:
        completed = bool(updates["completed"])
        assignments.extend(["completed = ?", "completed_at = ?"])
        values.extend([1 if completed else 0, _iso(_now()) if completed else None])

    assignments.append("updated_at = ?")
    values.extend([_iso(_now()), reminder_id, user["id"]])
    db.execute(
        f"UPDATE reminders SET {', '.join(assignments)} WHERE id = ? AND user_id = ?",
        values,
    )
    return _payload(_owned_reminder(db, user["id"], reminder_id))


@router.delete("/{reminder_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reminder(
    reminder_id: str,
    user: Annotated[sqlite3.Row, Depends(current_user)],
    db: Annotated[sqlite3.Connection, Depends(get_db)],
) -> Response:
    _owned_reminder(db, user["id"], reminder_id)
    db.execute("DELETE FROM reminders WHERE id = ? AND user_id = ?", (reminder_id, user["id"]))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
