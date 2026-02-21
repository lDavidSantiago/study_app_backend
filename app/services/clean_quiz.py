"""
Extracts data from the AI-generated quiz dict and persists it
into the database using the SQLAlchemy models.
"""

from datetime import datetime
from typing import Optional
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.models import (
    Question,
    QuestionChoice,
    QuestionEvidence,
    Quiz,
    QuizAttempt,
    QuizIssue,
)


async def save_quiz_to_db(
    quiz_data: dict,
    db: AsyncSession,
    session_id: uuid.UUID,
    user_id: Optional[uuid.UUID] = None,
    expires_at: Optional[datetime] = None,
) -> Quiz:
    """
    Receives the raw dict returned by the AI and creates all
    related rows: Quiz, QuizIssue, Question, QuestionChoice,
    QuestionEvidence. Returns the persisted Quiz object.
    """

    # -- 1. Quiz (from metadata) --
    metadata = quiz_data.get("metadata", {})

    quiz = Quiz(
        language=metadata.get("language"),
        topic=metadata.get("topic"),
        summary=metadata.get("summary"),
        notes_summary=metadata.get("notes_summary"),
        source_quality=metadata.get("source_quality"),
        session_id=session_id,
        user_id=user_id,
        expires_at=expires_at,
    )

    # -- 2. Issues --
    for issue in quiz_data.get("issues", []):
        quiz.issues.append(
            QuizIssue(
                type=issue.get("type"),
                detail=issue.get("detail"),
                color=issue.get("color"),
                suggested_user_fix=issue.get("suggested_user_fix"),
            )
        )

    # -- 3. Questions + choices + evidence --
    for q in quiz_data.get("quiz", []):
        question = Question(
            type=q.get("type"),
            difficulty=q.get("difficulty"),
            question=q.get("question"),
            answer=q.get("answer"),
            explanation=q.get("explanation"),
            low_confidence=q.get("low_confidence", False),
        )

        # Choices (keep original order)
        for idx, choice_text in enumerate(q.get("choices", [])):
            question.choices.append(
                QuestionChoice(
                    text=choice_text,
                    order=idx,
                )
            )

        # Evidence
        for ev in q.get("evidence", []):
            question.evidence.append(
                QuestionEvidence(
                    quote=ev.get("quote"),
                    location_hint=ev.get("location_hint"),
                )
            )

        quiz.questions.append(question)

    # -- 4. Persist --
    db.add(quiz)
    await db.commit()
    await db.refresh(quiz)

    return quiz


async def get_quiz_from_db(quiz_id: str, db: AsyncSession) -> dict:
    result = await db.execute(
        select(Quiz)
        .where(Quiz.id == quiz_id)
        .options(
            selectinload(Quiz.issues),
            selectinload(Quiz.questions).selectinload(Question.choices),
            selectinload(Quiz.questions).selectinload(Question.evidence),
        )
    )
    quiz = result.scalar_one_or_none()
    if not quiz:
        return None

    return {
        "metadata": {
            "language": quiz.language,
            "topic": quiz.topic,
            "source_quality": quiz.source_quality.value,
            "notes_summary": quiz.notes_summary,
            "summary": quiz.summary,
        },
        "issues": [
            {
                "type": issue.type,
                "detail": issue.detail,
                "color": issue.color,
                "suggested_user_fix": issue.suggested_user_fix,
            }
            for issue in quiz.issues
        ],
        "quiz": [
            {
                "id": str(question.id),
                "type": question.type,
                "difficulty": question.difficulty.value,
                "question": question.question,
                "answer": question.answer,
                "explanation": question.explanation,
                "low_confidence": question.low_confidence,
                "choices": [
                    choice.text
                    for choice in sorted(question.choices, key=lambda c: c.order)
                ],
                "evidence": [
                    {
                        "quote": ev.quote,
                        "location_hint": ev.location_hint,
                    }
                    for ev in question.evidence
                ],
            }
            for question in quiz.questions
        ],
    }


async def cleanup_expired_quizzes(db: AsyncSession) -> int:
    result = await db.execute(
        select(Quiz)
        .where(
            Quiz.user_id.is_(None),
            Quiz.expires_at.is_not(None),
            Quiz.expires_at < datetime.utcnow(),
        )
        .options(
            selectinload(Quiz.issues),
            selectinload(Quiz.questions).selectinload(Question.choices),
            selectinload(Quiz.questions).selectinload(Question.evidence),
            selectinload(Quiz.attempts).selectinload(QuizAttempt.answers),
        )
    )
    quizzes_to_delete = result.scalars().all()

    for quiz in quizzes_to_delete:
        await db.delete(quiz)

    await db.commit()
    return len(quizzes_to_delete)
