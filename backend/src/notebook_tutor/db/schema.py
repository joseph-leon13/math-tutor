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
    sa.Column("updated_at", sa.Text, nullable=False),
)

review_queue = sa.Table(
    "review_queue",
    metadata,
    sa.Column("skill_id", sa.Text, primary_key=True),
    sa.Column("due_at", sa.Text, nullable=False),
)
