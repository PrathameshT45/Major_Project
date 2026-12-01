from __future__ import annotations

import hashlib
import hmac
import logging
import os
import re
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Annotated, Literal, Optional
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.db.database import get_db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/auth", tags=["Authentication"])

SESSION_COOKIE = "cropsense_session"
PASSWORD_ITERATIONS = 260_000
EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$")
SPECIAL_CHARACTER_PATTERN = re.compile(r"[!@#$%^&*()_+\-=[\]{};':\"\\|,.<>/?`~]")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _isoformat(value: datetime) -> str:
    return value.isoformat()


def _normalize_email(value: str) -> str:
    return value.strip().lower()


def _is_strong_password(value: str) -> bool:
    return (
        len(value) >= 8
        and len(value) <= 128
        and any(character.isupper() for character in value)
        and any(character.islower() for character in value)
        and any(character.isdigit() for character in value)
        and SPECIAL_CHARACTER_PATTERN.search(value) is not None
    )


def _hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        PASSWORD_ITERATIONS,
    ).hex()
    return f"pbkdf2_sha256${PASSWORD_ITERATIONS}${salt}${digest}"


def _verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iterations, salt, expected_digest = stored_hash.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        actual_digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            int(iterations),
        ).hex()
        return hmac.compare_digest(actual_digest, expected_digest)
    except (ValueError, TypeError):
        return False


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _cookie_secure() -> bool:
    return os.getenv("AUTH_COOKIE_SECURE", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def _cookie_samesite() -> Literal["lax", "strict", "none"]:
    configured = os.getenv("AUTH_COOKIE_SAMESITE", "").strip().lower()
    if configured == "lax":
        return "lax"
    if configured == "strict":
        return "strict"
    if configured == "none":
        return "none"
    return "none" if _cookie_secure() else "lax"


def _expose_reset_url() -> bool:
    configured = os.getenv("AUTH_EXPOSE_RESET_URL")
    if configured is not None:
        return configured.strip().lower() in {"1", "true", "yes", "on"}
    return not _cookie_secure()


def _purge_expired_auth_records(conn: sqlite3.Connection) -> None:
    now = _isoformat(_utc_now())
    conn.execute("DELETE FROM auth_sessions WHERE expires_at <= ?", (now,))
    conn.execute("DELETE FROM password_reset_tokens WHERE expires_at <= ?", (now,))


def _set_session_cookie(response: Response, token: str, remember: bool) -> None:
    samesite = _cookie_samesite()
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=True,
        secure=_cookie_secure() or samesite == "none",
        samesite=samesite,
        path="/",
        max_age=60 * 60 * 24 * 30 if remember else None,
    )


def _clear_session_cookie(response: Response) -> None:
    samesite = _cookie_samesite()
    response.delete_cookie(
        key=SESSION_COOKIE,
        httponly=True,
        secure=_cookie_secure() or samesite == "none",
        samesite=samesite,
        path="/",
    )


def _create_session(
    conn: sqlite3.Connection,
    user_id: str,
    *,
    remember: bool,
) -> str:
    _purge_expired_auth_records(conn)
    token = secrets.token_urlsafe(32)
    now = _utc_now()
    expires_at = now + timedelta(days=30 if remember else 1)
    conn.execute(
        """
        INSERT INTO auth_sessions (token_hash, user_id, created_at, expires_at)
        VALUES (?, ?, ?, ?)
        """,
        (_hash_token(token), user_id, _isoformat(now), _isoformat(expires_at)),
    )
    return token


def _get_user_by_session(
    conn: sqlite3.Connection,
    token: Optional[str],
) -> Optional[sqlite3.Row]:
    if not token:
        return None
    row = conn.execute(
        """
        SELECT users.id, users.email, users.name
        FROM auth_sessions
        JOIN users ON users.id = auth_sessions.user_id
        WHERE auth_sessions.token_hash = ? AND auth_sessions.expires_at > ?
        """,
        (_hash_token(token), _isoformat(_utc_now())),
    ).fetchone()
    if row is None:
        conn.execute(
            "DELETE FROM auth_sessions WHERE token_hash = ?",
            (_hash_token(token),),
        )
    return row


def current_user(
    request: Request,
    db: Annotated[sqlite3.Connection, Depends(get_db)],
) -> sqlite3.Row:
    user = _get_user_by_session(db, request.cookies.get(SESSION_COOKIE))
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "SESSION_EXPIRED", "message": "Sign in to continue."},
        )
    return user


def _auth_error(
    status_code: int,
    code: str,
    message: str,
    *,
    field_errors: Optional[dict[str, str]] = None,
) -> None:
    detail: dict[str, object] = {"code": code, "message": message}
    if field_errors:
        detail["field_errors"] = field_errors
    raise HTTPException(status_code=status_code, detail=detail)


class RequestBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)


class SignInRequest(RequestBase):
    email: str = Field(min_length=1, max_length=254)
    password: str = Field(min_length=1, max_length=128)
    remember: bool = False

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        normalized = _normalize_email(value)
        if not EMAIL_PATTERN.fullmatch(normalized):
            raise ValueError("Enter a valid email address.")
        return normalized


class SignUpRequest(RequestBase):
    name: str = Field(min_length=2, max_length=80)
    email: str = Field(min_length=1, max_length=254)
    password: str = Field(min_length=8, max_length=128)
    agreedToTerms: bool

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if len(value.strip()) < 2:
            raise ValueError("Name must be at least 2 characters.")
        return value.strip()

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        normalized = _normalize_email(value)
        if not EMAIL_PATTERN.fullmatch(normalized):
            raise ValueError("Enter a valid email address.")
        return normalized

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not _is_strong_password(value):
            raise ValueError(
                "Use 8-128 characters with uppercase, lowercase, number, and special character."
            )
        return value

    @field_validator("agreedToTerms")
    @classmethod
    def validate_terms(cls, value: bool) -> bool:
        if not value:
            raise ValueError("You must accept the terms to continue.")
        return value


class ForgotPasswordRequest(RequestBase):
    email: str = Field(min_length=1, max_length=254)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        normalized = _normalize_email(value)
        if not EMAIL_PATTERN.fullmatch(normalized):
            raise ValueError("Enter a valid email address.")
        return normalized


class ResetPasswordRequest(RequestBase):
    token: str = Field(min_length=1, max_length=512)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not _is_strong_password(value):
            raise ValueError(
                "Use 8-128 characters with uppercase, lowercase, number, and special character."
            )
        return value


class AuthUser(BaseModel):
    id: str
    email: str
    name: str


class AuthResponse(BaseModel):
    user: AuthUser


class ForgotPasswordResponse(BaseModel):
    reset_url: Optional[str] = None


def _user_payload(row: sqlite3.Row) -> AuthUser:
    return AuthUser(id=row["id"], email=row["email"], name=row["name"])


@router.post("/signup", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def sign_up(
    payload: SignUpRequest,
    response: Response,
    db: Annotated[sqlite3.Connection, Depends(get_db)],
) -> AuthResponse:
    _purge_expired_auth_records(db)
    existing = db.execute(
        "SELECT id FROM users WHERE email = ?",
        (payload.email,),
    ).fetchone()
    if existing is not None:
        _auth_error(
            status.HTTP_409_CONFLICT,
            "EMAIL_TAKEN",
            "An account with that email already exists.",
            field_errors={"email": "An account with that email already exists."},
        )

    user_id = secrets.token_urlsafe(18)
    now = _isoformat(_utc_now())
    try:
        db.execute(
            """
            INSERT INTO users (id, email, name, password_hash, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                payload.email,
                payload.name,
                _hash_password(payload.password),
                now,
            ),
        )
    except sqlite3.IntegrityError:
        _auth_error(
            status.HTTP_409_CONFLICT,
            "EMAIL_TAKEN",
            "An account with that email already exists.",
            field_errors={"email": "An account with that email already exists."},
        )

    token = _create_session(db, user_id, remember=True)
    _set_session_cookie(response, token, remember=True)
    user = db.execute(
        "SELECT id, email, name FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    return AuthResponse(user=_user_payload(user))


@router.post("/signin", response_model=AuthResponse)
def sign_in(
    payload: SignInRequest,
    response: Response,
    db: Annotated[sqlite3.Connection, Depends(get_db)],
) -> AuthResponse:
    _purge_expired_auth_records(db)
    user = db.execute(
        "SELECT id, email, name, password_hash FROM users WHERE email = ?",
        (payload.email,),
    ).fetchone()
    if user is None or not _verify_password(payload.password, user["password_hash"]):
        _auth_error(
            status.HTTP_401_UNAUTHORIZED,
            "INVALID_CREDENTIALS",
            "Incorrect email or password.",
        )

    token = _create_session(db, user["id"], remember=payload.remember)
    _set_session_cookie(response, token, remember=payload.remember)
    return AuthResponse(user=_user_payload(user))


@router.get("/me", response_model=AuthResponse)
def get_session(user: Annotated[sqlite3.Row, Depends(current_user)]) -> AuthResponse:
    return AuthResponse(user=_user_payload(user))


@router.post("/signout", status_code=status.HTTP_204_NO_CONTENT)
def sign_out(
    request: Request,
    response: Response,
    db: Annotated[sqlite3.Connection, Depends(get_db)],
) -> Response:
    token = request.cookies.get(SESSION_COOKIE)
    if token:
        db.execute(
            "DELETE FROM auth_sessions WHERE token_hash = ?",
            (_hash_token(token),),
        )
    _clear_session_cookie(response)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
def forgot_password(
    payload: ForgotPasswordRequest,
    db: Annotated[sqlite3.Connection, Depends(get_db)],
) -> ForgotPasswordResponse:
    _purge_expired_auth_records(db)
    user = db.execute(
        "SELECT id FROM users WHERE email = ?",
        (payload.email,),
    ).fetchone()
    if user is None:
        return ForgotPasswordResponse()

    raw_token = secrets.token_urlsafe(32)
    now = _utc_now()
    db.execute(
        "UPDATE password_reset_tokens SET used_at = ? WHERE user_id = ? AND used_at IS NULL",
        (_isoformat(now), user["id"]),
    )
    db.execute(
        """
        INSERT INTO password_reset_tokens (token_hash, user_id, created_at, expires_at, used_at)
        VALUES (?, ?, ?, ?, NULL)
        """,
        (
            _hash_token(raw_token),
            user["id"],
            _isoformat(now),
            _isoformat(now + timedelta(minutes=30)),
        ),
    )

    if not _expose_reset_url():
        return ForgotPasswordResponse()

    frontend_base_url = os.getenv("FRONTEND_BASE_URL", "http://127.0.0.1:5173").rstrip("/")
    reset_url = f"{frontend_base_url}/reset-password?token={quote(raw_token)}"
    logger.info("Development password reset link: %s", reset_url)
    return ForgotPasswordResponse(reset_url=reset_url)


@router.post("/reset-password", status_code=status.HTTP_204_NO_CONTENT)
def reset_password(
    payload: ResetPasswordRequest,
    db: Annotated[sqlite3.Connection, Depends(get_db)],
) -> Response:
    now = _utc_now()
    record = db.execute(
        """
        SELECT users.id, users.password_hash
        FROM password_reset_tokens
        JOIN users ON users.id = password_reset_tokens.user_id
        WHERE password_reset_tokens.token_hash = ?
          AND password_reset_tokens.used_at IS NULL
          AND password_reset_tokens.expires_at > ?
        """,
        (_hash_token(payload.token), _isoformat(now)),
    ).fetchone()
    if record is None:
        _auth_error(
            status.HTTP_400_BAD_REQUEST,
            "RESET_TOKEN_INVALID",
            "This password reset link is expired or invalid.",
        )
    if _verify_password(payload.password, record["password_hash"]):
        _auth_error(
            status.HTTP_400_BAD_REQUEST,
            "PASSWORD_UNCHANGED",
            "Choose a password different from your previous password.",
            field_errors={"password": "Choose a different password."},
        )

    db.execute(
        "UPDATE users SET password_hash = ? WHERE id = ?",
        (_hash_password(payload.password), record["id"]),
    )
    db.execute(
        "UPDATE password_reset_tokens SET used_at = ? WHERE user_id = ? AND used_at IS NULL",
        (_isoformat(now), record["id"]),
    )
    db.execute("DELETE FROM auth_sessions WHERE user_id = ?", (record["id"],))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
