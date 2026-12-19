"""Persist user controls independently from the hosts and their credentials."""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "compute_preferences",
        sa.Column("backend_id", sa.Text, primary_key=True),
        sa.Column("position", sa.Integer, nullable=False, unique=True),
        sa.Column("enabled", sa.Boolean, nullable=False),
        sa.Column("away_for_repair", sa.Boolean, nullable=False),
        sa.CheckConstraint("position >= 0"),
        sa.CheckConstraint("enabled IN (0,1)"),
        sa.CheckConstraint("away_for_repair IN (0,1)"),
    )


def downgrade() -> None:
    raise NotImplementedError("migrations are forward-only")
