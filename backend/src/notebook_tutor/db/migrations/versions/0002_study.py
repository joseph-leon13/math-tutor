"""Practice sessions, FSRS per skill, and assessment history."""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "sessions",
        sa.Column("id", sa.Text, primary_key=True),
        sa.Column("skill_id", sa.Text, nullable=False),
        sa.Column("mode", sa.Text, nullable=False),
        sa.Column("started_at", sa.Text, nullable=False),
        sa.Column("updated_at", sa.Text, nullable=False),
        sa.Column("snapshot", sa.Text, nullable=False),
        sa.Column("score", sa.Float),
        sa.Column("graded_at", sa.Text),
        sa.Column("misses", sa.Integer, nullable=False, server_default="0"),
        sa.Column("active_seconds", sa.Float, nullable=False, server_default="0"),
        sa.CheckConstraint("score BETWEEN 0 AND 1"),
    )
    op.create_index("ix_sessions_skill", "sessions", ["skill_id", "graded_at"])
    op.create_index("ix_sessions_recent", "sessions", ["updated_at"])
    op.create_table(
        "phase_events",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("session_id", sa.Text, sa.ForeignKey("sessions.id"), nullable=False),
        sa.Column("submission", sa.Text, nullable=False),
        sa.Column("created_at", sa.Text, nullable=False),
    )
    op.create_index("ix_phase_events_session", "phase_events", ["session_id"])
    op.add_column("review_queue", sa.Column("card", sa.Text))
    op.add_column("mastery", sa.Column("mastered", sa.Boolean, nullable=False, server_default="0"))


def downgrade() -> None:
    raise NotImplementedError("migrations are forward-only")
