"""Keep activity dated when notebooks are resumed in another week."""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "study_activity",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("session_id", sa.Text, sa.ForeignKey("sessions.id"), nullable=False),
        sa.Column("at", sa.Text, nullable=False),
        sa.Column("seconds", sa.Float, nullable=False),
    )
    op.create_index("ix_study_activity_at", "study_activity", ["at"])
    op.create_index("ix_study_activity_session", "study_activity", ["session_id"])
    op.execute("""INSERT INTO study_activity(session_id,at,seconds)
        SELECT id,updated_at,active_seconds FROM sessions WHERE active_seconds>0""")
    op.drop_column("sessions", "active_seconds")


def downgrade() -> None:
    raise NotImplementedError("migrations are forward-only")
