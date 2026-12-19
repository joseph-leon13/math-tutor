"""SQLAlchemy Core description of the schema (no ORM). Migrations are the source of truth;
a test compares them with this metadata so the two cannot drift."""

import sqlalchemy as sa

metadata = sa.MetaData()

attempts = sa.Table(
    "attempts",
    metadata,
    sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
    sa.Column("problem_id", sa.Text, nullable=False),
    sa.Column("step_index", sa.Integer, nullable=False),
    sa.Column("latex", sa.Text, nullable=False),
    sa.Column("verdict", sa.Text, nullable=False),
    sa.Column("hint_level", sa.Integer, nullable=False, server_default="0"),
    sa.Column("backend_id", sa.Text, nullable=True),
    sa.Column("created_at", sa.Text, nullable=False),
)

mastery = sa.Table(
    "mastery",
    metadata,
    sa.Column("skill_id", sa.Text, primary_key=True),
    sa.Column("score", sa.Float, nullable=False, server_default="0"),
    sa.Column("mastered", sa.Boolean, nullable=False, server_default="0"),
    sa.Column("updated_at", sa.Text, nullable=False),
)

review_queue = sa.Table(
    "review_queue",
    metadata,
    sa.Column("skill_id", sa.Text, primary_key=True),
    sa.Column("due_at", sa.Text, nullable=False),
    sa.Column("card", sa.Text),
)

sessions = sa.Table(
    "sessions",
    metadata,
    sa.Column("id", sa.Text, primary_key=True),
    sa.Column("skill_id", sa.Text, nullable=False),
    sa.Column("mode", sa.Text, nullable=False),
    sa.Column("started_at", sa.Text, nullable=False),
    sa.Column("updated_at", sa.Text, nullable=False),
    sa.Column("snapshot", sa.Text, nullable=False),
    sa.Column("score", sa.Float),
    sa.Column("graded_at", sa.Text),
    sa.Column("misses", sa.Integer, nullable=False, server_default="0"),
)

phase_events = sa.Table(
    "phase_events",
    metadata,
    sa.Column("id", sa.Integer, primary_key=True),
    sa.Column("session_id", sa.Text, sa.ForeignKey("sessions.id"), nullable=False),
    sa.Column("submission", sa.Text, nullable=False),
    sa.Column("created_at", sa.Text, nullable=False),
)

study_activity = sa.Table(
    "study_activity",
    metadata,
    sa.Column("id", sa.Integer, primary_key=True),
    sa.Column("session_id", sa.Text, sa.ForeignKey("sessions.id"), nullable=False),
    sa.Column("at", sa.Text, nullable=False),
    sa.Column("seconds", sa.Float, nullable=False),
)

compute_preferences = sa.Table(
    "compute_preferences",
    metadata,
    sa.Column("backend_id", sa.Text, primary_key=True),
    sa.Column("position", sa.Integer, nullable=False, unique=True),
    sa.Column("enabled", sa.Boolean, nullable=False),
    sa.Column("away_for_repair", sa.Boolean, nullable=False),
)
