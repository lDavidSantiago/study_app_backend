import os
import uuid

from fastapi import Request, Response


SESSION_COOKIE_NAME = "study_session_id"
SESSION_COOKIE_MAX_AGE_SECONDS = 60 * 60 * 24 * 30  # 30 days


def _parse_uuid(value: str | None) -> uuid.UUID | None:
    if not value:
        return None
    try:
        return uuid.UUID(value)
    except (ValueError, TypeError):
        return None


def ensure_session_id(request: Request, response: Response) -> uuid.UUID:
    """
    Ensures the request has an anonymous session id.
    If missing/invalid, generates one and stores it in an HttpOnly cookie.
    """
    cookie_value = request.cookies.get(SESSION_COOKIE_NAME)
    session_id = _parse_uuid(cookie_value)

    if session_id is not None:
        return session_id

    session_id = uuid.uuid4()
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=str(session_id),
        max_age=SESSION_COOKIE_MAX_AGE_SECONDS,
        httponly=True,
        secure=os.getenv("COOKIE_SECURE", "false").lower() == "true",
        samesite="lax",
        path="/",
    )
    return session_id
