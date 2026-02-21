from fastapi import APIRouter, Depends, Request, Response
from app.database.db import get_db
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.clean_quiz import get_quiz_from_db
from app.services.identity import ensure_session_id

router = APIRouter()

@router.get("/quiz/{quiz_id}")
async def get_quiz(
    quiz_id: str,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    ensure_session_id(request, response)
    return await get_quiz_from_db(quiz_id, db)
