"""initial platform baseline

Revision ID: 20261206_0001
Revises:
Create Date: 2026-12-06
"""

from alembic import op
import sqlalchemy as sa

revision = "20261206_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "platform_health_probe",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )


def downgrade() -> None:
    op.drop_table("platform_health_probe")
