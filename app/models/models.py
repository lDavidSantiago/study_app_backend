from datetime import datetime
from typing import List, Optional
import enum
from sqlalchemy.dialects.postgresql import UUID

from sqlalchemy import ForeignKey, Text, String, Integer, Boolean, Enum, func, Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
import uuid

# ─── BASE ─────────────────────────────────────────────────────────────────────

from app.database.db import Base



# ─── ENUMS ────────────────────────────────────────────────────────────────────

class SourceQuality(str, enum.Enum):
    grounded    = "grounded"
    generic     = "generic"
    low_quality = "low_quality"


class Difficulty(str, enum.Enum):
    easy   = "easy"
    medium = "medium"
    hard   = "hard"


# ─── QUIZ ─────────────────────────────────────────────────────────────────────

class Quiz(Base):
    __tablename__ = "quizzes"
    __table_args__ = (
        Index("idx_quizzes_session_id_created_at", "session_id", "created_at"),
        Index("idx_quizzes_user_id_created_at", "user_id", "created_at"),
        Index("idx_quizzes_expires_at", "expires_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    language:       Mapped[str]           = mapped_column(String(10))
    topic:          Mapped[str]           = mapped_column(String(200))
    summary:        Mapped[str]           = mapped_column(Text)
    notes_summary:  Mapped[str]           = mapped_column(Text)
    source_quality: Mapped[SourceQuality] = mapped_column(Enum(SourceQuality))
    session_id:     Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    user_id:        Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    expires_at:     Mapped[Optional[datetime]] = mapped_column(nullable=True)
    created_at:     Mapped[datetime]      = mapped_column(server_default=func.now())

    issues:    Mapped[List["QuizIssue"]]   = relationship(back_populates="quiz", cascade="all, delete-orphan")
    questions: Mapped[List["Question"]]    = relationship(back_populates="quiz", cascade="all, delete-orphan")
    attempts:  Mapped[List["QuizAttempt"]] = relationship(back_populates="quiz", cascade="all, delete-orphan")


# ─── ISSUES ───────────────────────────────────────────────────────────────────

class QuizIssue(Base):
    __tablename__ = "quiz_issues"

    id:                 Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    quiz_id:            Mapped[uuid.UUID] = mapped_column(ForeignKey("quizzes.id"))
    type:               Mapped[str] = mapped_column(String(100))
    detail:             Mapped[str] = mapped_column(Text)
    color:              Mapped[str] = mapped_column(String(20))
    suggested_user_fix: Mapped[str] = mapped_column(Text)

    quiz: Mapped["Quiz"] = relationship(back_populates="issues")


# ─── QUESTION ─────────────────────────────────────────────────────────────────

class Question(Base):
    __tablename__ = "questions"

    id:             Mapped[uuid.UUID]        = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    quiz_id:        Mapped[uuid.UUID]        = mapped_column(ForeignKey("quizzes.id"))
    type:           Mapped[str]        = mapped_column(String(50))
    difficulty:     Mapped[Difficulty] = mapped_column(Enum(Difficulty))
    question:       Mapped[str]        = mapped_column(Text)
    answer:         Mapped[str]        = mapped_column(Text)
    explanation:    Mapped[str]        = mapped_column(Text)
    low_confidence: Mapped[bool]       = mapped_column(Boolean, default=False)

    quiz:     Mapped["Quiz"]                   = relationship(back_populates="questions")
    choices:  Mapped[List["QuestionChoice"]]   = relationship(back_populates="question", cascade="all, delete-orphan")
    evidence: Mapped[List["QuestionEvidence"]] = relationship(back_populates="question", cascade="all, delete-orphan")
    answers:  Mapped[List["UserAnswer"]]       = relationship(back_populates="question")


# ─── CHOICES ──────────────────────────────────────────────────────────────────

class QuestionChoice(Base):
    __tablename__ = "question_choices"

    id:          Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    question_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("questions.id"))
    text:        Mapped[str] = mapped_column(Text)
    order:       Mapped[int] = mapped_column(Integer)

    question: Mapped["Question"] = relationship(back_populates="choices")


# ─── EVIDENCE ─────────────────────────────────────────────────────────────────

class QuestionEvidence(Base):
    __tablename__ = "question_evidence"

    id:            Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    question_id:   Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("questions.id"))
    quote:         Mapped[str] = mapped_column(Text)
    location_hint: Mapped[str] = mapped_column(String(300))

    question: Mapped["Question"] = relationship(back_populates="evidence")


# ─── QUIZ ATTEMPT ─────────────────────────────────────────────────────────────

class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id:          Mapped[int]              = mapped_column(Integer, primary_key=True, autoincrement=True)
    quiz_id:     Mapped[uuid.UUID]              = mapped_column(UUID(as_uuid=True), ForeignKey("quizzes.id"))
    session_id:  Mapped[uuid.UUID]              = mapped_column(UUID(as_uuid=True))        # cookie UUID — always present
    user_id:     Mapped[Optional[uuid.UUID]]    = mapped_column(UUID(as_uuid=True), nullable=True)  # None if anonymous
    score:       Mapped[Optional[int]]    = mapped_column(Integer, nullable=True)
    total:       Mapped[Optional[int]]    = mapped_column(Integer, nullable=True)
    completed:   Mapped[bool]             = mapped_column(Boolean, default=False)
    started_at:  Mapped[datetime]         = mapped_column(server_default=func.now())
    finished_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)

    quiz:    Mapped["Quiz"]            = relationship(back_populates="attempts")
    answers: Mapped[List["UserAnswer"]]= relationship(back_populates="attempt", cascade="all, delete-orphan")


# ─── USER ANSWER ──────────────────────────────────────────────────────────────

class UserAnswer(Base):
    __tablename__ = "user_answers"

    id:          Mapped[int]      = mapped_column(Integer, primary_key=True, autoincrement=True)
    attempt_id:  Mapped[int]      = mapped_column(Integer, ForeignKey("quiz_attempts.id"))
    question_id: Mapped[uuid.UUID]      = mapped_column(UUID(as_uuid=True), ForeignKey("questions.id"))
    user_answer: Mapped[str]      = mapped_column(Text)
    is_correct:  Mapped[bool]     = mapped_column(Boolean)
    answered_at: Mapped[datetime] = mapped_column(server_default=func.now())

    attempt:  Mapped["QuizAttempt"] = relationship(back_populates="answers")
    question: Mapped["Question"]    = relationship(back_populates="answers")
