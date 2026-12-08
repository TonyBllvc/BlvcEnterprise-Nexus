"""BLVCVision basketball data core

Revision ID: 20261208_0002
Revises: 20261206_0001
Create Date: 2026-12-08
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "20261208_0002"
down_revision = "20261206_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "vision_competition",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("external_id", sa.String(255), nullable=False, unique=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.create_table(
        "vision_season",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("competition_id", sa.UUID(), sa.ForeignKey("vision_competition.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("external_id", sa.String(255), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.UniqueConstraint("competition_id", "external_id", name="uq_vision_season_competition_external"),
    )
    op.create_table(
        "vision_team",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("external_id", sa.String(255), nullable=False, unique=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.create_table(
        "vision_team_alias",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("team_id", sa.UUID(), sa.ForeignKey("vision_team.id", ondelete="CASCADE"), nullable=False),
        sa.Column("alias", sa.String(255), nullable=False),
        sa.Column("source_id", sa.String(255), nullable=True),
        sa.UniqueConstraint("team_id", "alias", "source_id", name="uq_vision_team_alias"),
    )
    op.create_table(
        "vision_player",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("external_id", sa.String(255), nullable=False, unique=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.create_table(
        "vision_player_alias",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("player_id", sa.UUID(), sa.ForeignKey("vision_player.id", ondelete="CASCADE"), nullable=False),
        sa.Column("alias", sa.String(255), nullable=False),
        sa.Column("source_id", sa.String(255), nullable=True),
        sa.UniqueConstraint("player_id", "alias", "source_id", name="uq_vision_player_alias"),
    )
    op.create_table(
        "vision_fixture",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("season_id", sa.UUID(), sa.ForeignKey("vision_season.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("external_id", sa.String(255), nullable=False),
        sa.Column("home_team_id", sa.UUID(), sa.ForeignKey("vision_team.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("away_team_id", sa.UUID(), sa.ForeignKey("vision_team.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.UniqueConstraint("season_id", "external_id", name="uq_vision_fixture_season_external"),
        sa.CheckConstraint("home_team_id <> away_team_id", name="ck_vision_fixture_distinct_teams"),
        sa.CheckConstraint("status IN ('scheduled','delayed','postponed','in_progress','suspended','completed','cancelled')", name="ck_vision_fixture_status"),
    )
    op.create_table(
        "vision_fixture_result",
        sa.Column("fixture_id", sa.UUID(), sa.ForeignKey("vision_fixture.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("home_score", sa.Integer(), nullable=False),
        sa.Column("away_score", sa.Integer(), nullable=False),
        sa.Column("went_to_overtime", sa.Boolean(), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("verification_status", sa.String(32), nullable=False),
        sa.Column("source_ids", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.CheckConstraint("home_score >= 0", name="ck_vision_result_home_score"),
        sa.CheckConstraint("away_score >= 0", name="ck_vision_result_away_score"),
        sa.CheckConstraint("verification_status IN ('unverified','verified')", name="ck_vision_result_verification"),
    )
    op.create_table(
        "vision_team_game_stat",
        sa.Column("fixture_id", sa.UUID(), sa.ForeignKey("vision_fixture.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("team_id", sa.UUID(), sa.ForeignKey("vision_team.id", ondelete="RESTRICT"), primary_key=True),
        sa.Column("field_goals_made", sa.Integer(), nullable=False),
        sa.Column("field_goals_attempted", sa.Integer(), nullable=False),
        sa.Column("three_pointers_made", sa.Integer(), nullable=False),
        sa.Column("three_pointers_attempted", sa.Integer(), nullable=False),
        sa.Column("free_throws_made", sa.Integer(), nullable=False),
        sa.Column("free_throws_attempted", sa.Integer(), nullable=False),
        sa.Column("offensive_rebounds", sa.Integer(), nullable=True),
        sa.Column("defensive_rebounds", sa.Integer(), nullable=True),
        sa.Column("total_rebounds", sa.Integer(), nullable=True),
        sa.Column("assists", sa.Integer(), nullable=True),
        sa.Column("steals", sa.Integer(), nullable=True),
        sa.Column("blocks", sa.Integer(), nullable=True),
        sa.Column("turnovers", sa.Integer(), nullable=True),
        sa.Column("fouls", sa.Integer(), nullable=True),
        sa.CheckConstraint("field_goals_made >= 0 AND field_goals_made <= field_goals_attempted", name="ck_vision_team_fg"),
        sa.CheckConstraint("three_pointers_made >= 0 AND three_pointers_made <= three_pointers_attempted", name="ck_vision_team_three"),
        sa.CheckConstraint("free_throws_made >= 0 AND free_throws_made <= free_throws_attempted", name="ck_vision_team_ft"),
    )
    op.create_table(
        "vision_player_game_stat",
        sa.Column("fixture_id", sa.UUID(), sa.ForeignKey("vision_fixture.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("team_id", sa.UUID(), sa.ForeignKey("vision_team.id", ondelete="RESTRICT"), primary_key=True),
        sa.Column("player_id", sa.UUID(), sa.ForeignKey("vision_player.id", ondelete="RESTRICT"), primary_key=True),
        sa.Column("minutes", sa.Numeric(5, 2), nullable=True),
        sa.Column("points", sa.Integer(), nullable=True),
        sa.Column("field_goals_made", sa.Integer(), nullable=True),
        sa.Column("field_goals_attempted", sa.Integer(), nullable=True),
        sa.Column("three_pointers_made", sa.Integer(), nullable=True),
        sa.Column("three_pointers_attempted", sa.Integer(), nullable=True),
        sa.Column("free_throws_made", sa.Integer(), nullable=True),
        sa.Column("free_throws_attempted", sa.Integer(), nullable=True),
        sa.Column("offensive_rebounds", sa.Integer(), nullable=True),
        sa.Column("defensive_rebounds", sa.Integer(), nullable=True),
        sa.Column("total_rebounds", sa.Integer(), nullable=True),
        sa.Column("assists", sa.Integer(), nullable=True),
        sa.Column("steals", sa.Integer(), nullable=True),
        sa.Column("blocks", sa.Integer(), nullable=True),
        sa.Column("turnovers", sa.Integer(), nullable=True),
        sa.Column("fouls", sa.Integer(), nullable=True),
        sa.CheckConstraint("minutes IS NULL OR minutes >= 0", name="ck_vision_player_minutes"),
    )
    op.create_table(
        "vision_raw_import",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("dataset_id", sa.String(255), nullable=False, unique=True),
        sa.Column("schema_version", sa.String(32), nullable=False),
        sa.Column("dataset_type", sa.String(64), nullable=False),
        sa.Column("source_type", sa.String(64), nullable=False),
        sa.Column("original_filename", sa.String(255), nullable=False),
        sa.Column("storage_key", sa.String(255), nullable=False, unique=True),
        sa.Column("sha256", sa.String(64), nullable=False),
        sa.Column("byte_length", sa.Integer(), nullable=False),
        sa.Column("media_type", sa.String(128), nullable=False),
        sa.Column("state", sa.String(32), nullable=False),
        sa.Column("quality_report", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("quarantine", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.CheckConstraint("byte_length >= 0", name="ck_vision_raw_byte_length"),
        sa.CheckConstraint("state IN ('received','parsing','staged','applied','failed')", name="ck_vision_raw_state"),
    )
    op.create_table(
        "vision_apply_audit",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("dataset_id", sa.String(255), nullable=False),
        sa.Column("action", sa.String(64), nullable=False),
        sa.Column("actor", sa.String(255), nullable=False),
        sa.Column("idempotency_key", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.UniqueConstraint("dataset_id", "idempotency_key", name="uq_vision_apply_dataset_key"),
    )


def downgrade() -> None:
    for table in (
        "vision_apply_audit", "vision_raw_import", "vision_player_game_stat",
        "vision_team_game_stat", "vision_fixture_result", "vision_fixture",
        "vision_player_alias", "vision_player", "vision_team_alias", "vision_team",
        "vision_season", "vision_competition",
    ):
        op.drop_table(table)
