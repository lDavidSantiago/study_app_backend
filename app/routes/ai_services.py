from datetime import datetime, timedelta
import uuid

from fastapi import APIRouter, Depends, Request, Response
from app.services.ai_services import main
from app.schemas.ai_promps import QuizRequest
from app.database.db import get_db
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.clean_quiz import save_quiz_to_db
from app.services.auth import get_current_user_optional
from app.services.identity import ensure_session_id

router = APIRouter()


@router.post("/quiz")
async def create_quiz(
    request: QuizRequest,
    http_request: Request,
    response: Response,
    current_user_id: uuid.UUID | None = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db),
):
    # Anonymous identity: always ensure a stable session cookie exists.
    session_id = ensure_session_id(http_request, response)
    expires_at = None
    if current_user_id is None:
        expires_at = datetime.utcnow() + timedelta(days=7)

    quiz_data = main(request.message, request.notes_text)  # AI response dict
    quiz = await save_quiz_to_db(
        quiz_data=quiz_data,
        db=db,
        session_id=session_id,
        user_id=current_user_id,
        expires_at=expires_at,
    )
    return {
        "quiz_id": str(quiz.id),
        "expires_at": quiz.expires_at.isoformat() if quiz.expires_at else None,
        "quiz": quiz_data,
    }

