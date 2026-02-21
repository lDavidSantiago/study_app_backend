"""add quiz ownership and ttl

Revision ID: 9fd6525df3cb
Revises: 3a79d6dcf120
Create Date: 2026-02-21 22:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "9fd6525df3cb"
down_revision: Union[str, Sequence[str], None] = "3a79d6dcf120"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("quizzes", sa.Column("session_id", sa.UUID(), nullable=True))
    op.add_column("quizzes", sa.Column("user_id", sa.UUID(), nullable=True))
    op.add_column("quizzes", sa.Column("expires_at", sa.DateTime(), nullable=True))

    op.create_index(
        "idx_quizzes_session_id_created_at",
        "quizzes",
        ["session_id", "created_at"],
        unique=False,
    )
    op.create_index(
        "idx_quizzes_user_id_created_at",
        "quizzes",
        ["user_id", "created_at"],
        unique=False,
    )
    op.create_index(
        "idx_quizzes_expires_at",
        "quizzes",
        ["expires_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("idx_quizzes_expires_at", table_name="quizzes")
    op.drop_index("idx_quizzes_user_id_created_at", table_name="quizzes")
    op.drop_index("idx_quizzes_session_id_created_at", table_name="quizzes")

    op.drop_column("quizzes", "expires_at")
    op.drop_column("quizzes", "user_id")
    op.drop_column("quizzes", "session_id")
