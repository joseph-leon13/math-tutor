"""Initial schema: attempts, mastery, review_queue.

Revision ID: 0001
Revises:
"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "attempts",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("problem_id", sa.Text, nullable=False),
        sa.Column("step_index", sa.Integer, nullable=False),
        sa.Column("latex", sa.Text, nullable=False),
        sa.Column("verdict", sa.Text, nullable=False),
        sa.Column("hint_level", sa.Integer, nullable=False, server_default="0"),
        sa.Column("backend_id", sa.Text, nullable=True),
        sa.Column("created_at", sa.Text, nullable=False),
        sa.CheckConstraint(
            "verdict IN ('correct', 'incorrect', 'unparseable', 'inconclusive')",
            name="ck_attempts_verdict",
        ),
        sa.CheckConstraint("hint_level BETWEEN 0 AND 3", name="ck_attempts_hint_level"),
    )
    op.create_index("ix_attempts_problem_step", "attempts", ["problem_id", "step_index"])
    op.create_table(
        "mastery",
        sa.Column("skill_id", sa.Text, primary_key=True),
        sa.Column("score", sa.Float, nullable=False, server_default="0"),
        sa.Column("updated_at", sa.Text, nullable=False),
        sa.CheckConstraint("score BETWEEN 0 AND 1", name="ck_mastery_score"),
    )
    op.create_table(
        "review_queue",
        sa.Column("skill_id", sa.Text, primary_key=True),
        sa.Column("due_at", sa.Text, nullable=False),
    )
    op.create_index("ix_review_queue_due_at", "review_queue", ["due_at"])


def downgrade() -> None:
    raise NotImplementedError("migrations are forward-only; add a new revision instead")
