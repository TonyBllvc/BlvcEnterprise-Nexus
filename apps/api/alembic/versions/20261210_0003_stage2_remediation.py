"""Stage 2 remediation data model

Revision ID: 20261210_0003
Revises: 20261208_0002
Create Date: 2026-12-10
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "20261210_0003"
down_revision = "20261208_0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "vision_source",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("source_key", sa.String(255), nullable=False, unique=True),
        sa.Column("source_type", sa.String(64), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("url", sa.String(2048), nullable=True),
        sa.Column("publisher", sa.String(255), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("retrieved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("verification_status", sa.String(32), nullable=False),
        sa.Column("reliability_level", sa.String(64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.CheckConstraint(
            "verification_status IN ('unverified','verified')",
            name="ck_vision_source_verification",
        ),
    )

    op.create_table(
        "vision_competition_alias",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column(
            "competition_id",
            sa.UUID(),
            sa.ForeignKey("vision_competition.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("alias", sa.String(255), nullable=False),
        sa.Column(
            "source_id",
            sa.String(255),
            sa.ForeignKey("vision_source.source_key", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.UniqueConstraint(
            "competition_id",
            "alias",
            "source_id",
            name="uq_vision_competition_alias",
        ),
    )
    op.create_index(
        "uq_vision_competition_alias_source_null",
        "vision_competition_alias",
        ["competition_id", "alias"],
        unique=True,
        postgresql_where=sa.text("source_id IS NULL"),
    )

    op.create_table(
        "vision_season_alias",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column(
            "season_id",
            sa.UUID(),
            sa.ForeignKey("vision_season.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("alias", sa.String(255), nullable=False),
        sa.Column(
            "source_id",
            sa.String(255),
            sa.ForeignKey("vision_source.source_key", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.UniqueConstraint(
            "season_id",
            "alias",
            "source_id",
            name="uq_vision_season_alias",
        ),
    )
    op.create_index(
        "uq_vision_season_alias_source_null",
        "vision_season_alias",
        ["season_id", "alias"],
        unique=True,
        postgresql_where=sa.text("source_id IS NULL"),
    )

    op.create_table(
        "vision_fixture_participant",
        sa.Column(
            "fixture_id",
            sa.UUID(),
            sa.ForeignKey("vision_fixture.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "team_id",
            sa.UUID(),
            sa.ForeignKey("vision_team.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("side", sa.String(16), nullable=False),
        sa.PrimaryKeyConstraint("fixture_id", "team_id", name="pk_vision_fixture_participant"),
        sa.UniqueConstraint("fixture_id", "side", name="uq_vision_fixture_participant_side"),
        sa.CheckConstraint("side IN ('home','away')", name="ck_vision_fixture_participant_side"),
    )
    op.execute(
        """
        INSERT INTO vision_fixture_participant (fixture_id, team_id, side)
        SELECT id, home_team_id, 'home' FROM vision_fixture
        UNION ALL
        SELECT id, away_team_id, 'away' FROM vision_fixture
        """
    )
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM vision_player_game_stat) THEN
                RAISE EXCEPTION
                    'R1 cannot infer existing player fixture/team/player membership; owner reconciliation required';
            END IF;
            IF EXISTS (
                SELECT 1
                FROM vision_fixture AS f
                LEFT JOIN vision_fixture_result AS r ON r.fixture_id = f.id
                WHERE (f.status = 'completed' AND (
                    r.fixture_id IS NULL
                    OR r.completed_at IS NULL
                    OR r.verification_status <> 'verified'
                ))
                   OR (f.status <> 'completed' AND r.fixture_id IS NOT NULL)
            ) THEN
                RAISE EXCEPTION
                    'R1 cannot preserve inconsistent legacy fixture/result state; owner reconciliation required';
            END IF;
            IF EXISTS (
                SELECT 1 FROM vision_fixture_result
                WHERE verification_status = 'verified'
            ) THEN
                RAISE EXCEPTION
                    'R1 cannot synthesize missing source lineage for verified legacy results; owner reconciliation required';
            END IF;
        END;
        $$;
        """
    )

    op.create_table(
        "vision_fixture_period",
        sa.Column(
            "fixture_id",
            sa.UUID(),
            sa.ForeignKey("vision_fixture.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("period_number", sa.Integer(), nullable=False),
        sa.Column("period_type", sa.String(16), nullable=False),
        sa.Column("home_score", sa.Integer(), nullable=False),
        sa.Column("away_score", sa.Integer(), nullable=False),
        sa.Column(
            "source_id",
            sa.UUID(),
            sa.ForeignKey("vision_source.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.PrimaryKeyConstraint("fixture_id", "period_number", name="pk_vision_fixture_period"),
        sa.UniqueConstraint("fixture_id", "period_number", "period_type", name="uq_vision_fixture_period_type"),
        sa.CheckConstraint("period_number > 0", name="ck_vision_fixture_period_number"),
        sa.CheckConstraint("period_type IN ('quarter','overtime')", name="ck_vision_fixture_period_type"),
        sa.CheckConstraint("home_score >= 0", name="ck_vision_fixture_period_home_score"),
        sa.CheckConstraint("away_score >= 0", name="ck_vision_fixture_period_away_score"),
    )

    op.create_table(
        "vision_fixture_lineup",
        sa.Column(
            "fixture_id",
            sa.UUID(),
            sa.ForeignKey("vision_fixture.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("team_id", sa.UUID(), nullable=False),
        sa.Column(
            "player_id",
            sa.UUID(),
            sa.ForeignKey("vision_player.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "source_id",
            sa.UUID(),
            sa.ForeignKey("vision_source.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column("coverage_status", sa.String(32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.PrimaryKeyConstraint("fixture_id", "team_id", "player_id", name="pk_vision_fixture_lineup"),
        sa.ForeignKeyConstraint(
            ("fixture_id", "team_id"),
            ("vision_fixture_participant.fixture_id", "vision_fixture_participant.team_id"),
            name="fk_vision_fixture_lineup_participant",
            ondelete="RESTRICT",
        ),
        sa.CheckConstraint(
            "coverage_status IN ('available','unverified','unavailable')",
            name="ck_vision_fixture_lineup_coverage",
        ),
    )

    op.create_table(
        "vision_import_item",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column(
            "raw_import_id",
            sa.UUID(),
            sa.ForeignKey("vision_raw_import.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("item_type", sa.String(64), nullable=False),
        sa.Column("record_identity", sa.String(255), nullable=False),
        sa.Column("schema_version", sa.String(32), nullable=False),
        sa.Column("validation_state", sa.String(32), nullable=False),
        sa.Column("submitted_payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("candidate_payload", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("quarantine", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("checkpoint", sa.String(64), nullable=False, server_default="received"),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("error_code", sa.String(64), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.UniqueConstraint(
            "raw_import_id",
            "item_type",
            "record_identity",
            "schema_version",
            name="uq_vision_import_item_record",
        ),
        sa.CheckConstraint(
            "validation_state IN ('pending','valid','staged','quarantined','ambiguous','conflicting','applied','failed')",
            name="ck_vision_import_item_validation_state",
        ),
        sa.CheckConstraint("attempts >= 0", name="ck_vision_import_item_attempts"),
    )

    op.create_table(
        "vision_storage_orphan",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("storage_key", sa.String(255), nullable=False, unique=True),
        sa.Column("original_filename", sa.String(255), nullable=True),
        sa.Column("sha256", sa.String(64), nullable=False),
        sa.Column("byte_length", sa.Integer(), nullable=False),
        sa.Column("media_type", sa.String(128), nullable=True),
        sa.Column("reason", sa.String(64), nullable=False),
        sa.Column("state", sa.String(32), nullable=False),
        sa.Column(
            "raw_import_id",
            sa.UUID(),
            sa.ForeignKey("vision_raw_import.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column("discovered_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("reconciled_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("byte_length >= 0", name="ck_vision_storage_orphan_byte_length"),
        sa.CheckConstraint(
            "reason IN ('database_failure','duplicate_receive','missing_receipt','missing_file')",
            name="ck_vision_storage_orphan_reason",
        ),
        sa.CheckConstraint(
            "state IN ('pending','reconciled','ignored')",
            name="ck_vision_storage_orphan_state",
        ),
    )

    op.create_table(
        "vision_reconciliation_decision",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("entity_type", sa.String(64), nullable=False),
        sa.Column("submitted_identity", sa.String(255), nullable=False),
        sa.Column(
            "source_id",
            sa.String(255),
            sa.ForeignKey("vision_source.source_key", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column("context", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("candidates", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("decision_state", sa.String(32), nullable=False),
        sa.Column("canonical_entity_type", sa.String(64), nullable=True),
        sa.Column("canonical_entity_id", sa.UUID(), nullable=True),
        sa.Column("actor", sa.String(255), nullable=True),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.CheckConstraint(
            "decision_state IN ('pending','approved','rejected','ambiguous','conflicting')",
            name="ck_vision_reconciliation_decision_state",
        ),
        sa.CheckConstraint(
            "(decision_state = 'approved' AND canonical_entity_type IS NOT NULL AND canonical_entity_id IS NOT NULL)"
            " OR (decision_state <> 'approved')",
            name="ck_vision_reconciliation_decision_approval",
        ),
    )

    op.create_table(
        "vision_source_lineage",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column(
            "source_id",
            sa.UUID(),
            sa.ForeignKey("vision_source.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "raw_import_id",
            sa.UUID(),
            sa.ForeignKey("vision_raw_import.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "import_item_id",
            sa.UUID(),
            sa.ForeignKey("vision_import_item.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column("entity_type", sa.String(64), nullable=False),
        sa.Column("entity_id", sa.UUID(), nullable=False),
        sa.Column("source_record_id", sa.String(255), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("retrieved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("verification_status", sa.String(32), nullable=False),
        sa.Column("evidence", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.CheckConstraint(
            "verification_status IN ('unverified','verified')",
            name="ck_vision_source_lineage_verification",
        ),
    )

    op.create_table(
        "vision_apply_operation",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column(
            "raw_import_id",
            sa.UUID(),
            sa.ForeignKey("vision_raw_import.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("operation_key", sa.String(255), nullable=False, unique=True),
        sa.Column("request_fingerprint", sa.String(64), nullable=False, server_default=""),
        sa.Column("state", sa.String(32), nullable=False),
        sa.Column("result", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("error_code", sa.String(64), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("recovery", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("attempt_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.CheckConstraint(
            "state IN ('pending','running','succeeded','failed','interrupted')",
            name="ck_vision_apply_operation_state",
        ),
        sa.CheckConstraint("attempt_count >= 0", name="ck_vision_apply_operation_attempt_count"),
    )

    op.create_table(
        "vision_canonical_revision",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("entity_type", sa.String(64), nullable=False),
        sa.Column("entity_id", sa.UUID(), nullable=False),
        sa.Column("revision_number", sa.Integer(), nullable=False),
        sa.Column("change_type", sa.String(32), nullable=False),
        sa.Column("before", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("after", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "raw_import_id",
            sa.UUID(),
            sa.ForeignKey("vision_raw_import.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column(
            "import_item_id",
            sa.UUID(),
            sa.ForeignKey("vision_import_item.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column("actor", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.UniqueConstraint(
            "entity_type",
            "entity_id",
            "revision_number",
            name="uq_vision_canonical_revision",
        ),
        sa.CheckConstraint("revision_number > 0", name="ck_vision_canonical_revision_number"),
        sa.CheckConstraint(
            "change_type IN ('create','update','correction','delete')",
            name="ck_vision_canonical_revision_change_type",
        ),
    )

    op.create_table(
        "vision_correction",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("target_entity_type", sa.String(64), nullable=False),
        sa.Column("target_entity_id", sa.UUID(), nullable=False),
        sa.Column("field_path", sa.String(255), nullable=False),
        sa.Column("old_value", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("new_value", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column(
            "raw_import_id",
            sa.UUID(),
            sa.ForeignKey("vision_raw_import.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "import_item_id",
            sa.UUID(),
            sa.ForeignKey("vision_import_item.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("actor", sa.String(255), nullable=False),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )

    op.create_foreign_key(
        "fk_vision_team_alias_source",
        "vision_team_alias",
        "vision_source",
        ["source_id"],
        ["source_key"],
        ondelete="RESTRICT",
    )
    op.create_foreign_key(
        "fk_vision_player_alias_source",
        "vision_player_alias",
        "vision_source",
        ["source_id"],
        ["source_key"],
        ondelete="RESTRICT",
    )
    op.create_index(
        "uq_vision_team_alias_source_null",
        "vision_team_alias",
        ["team_id", "alias"],
        unique=True,
        postgresql_where=sa.text("source_id IS NULL"),
    )
    op.create_index(
        "uq_vision_player_alias_source_null",
        "vision_player_alias",
        ["player_id", "alias"],
        unique=True,
        postgresql_where=sa.text("source_id IS NULL"),
    )

    op.drop_constraint("ck_vision_raw_state", "vision_raw_import", type_="check")
    op.create_check_constraint(
        "ck_vision_raw_state",
        "vision_raw_import",
        "state IN ('received','parsing','staged','applied','partially_failed','failed','interrupted')",
    )

    op.drop_constraint("vision_team_game_stat_team_id_fkey", "vision_team_game_stat", type_="foreignkey")
    op.drop_constraint("vision_team_game_stat_fixture_id_fkey", "vision_team_game_stat", type_="foreignkey")
    op.create_foreign_key(
        "fk_vision_team_game_stat_fixture",
        "vision_team_game_stat",
        "vision_fixture",
        ["fixture_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_vision_team_game_stat_participant",
        "vision_team_game_stat",
        "vision_fixture_participant",
        ["fixture_id", "team_id"],
        ["fixture_id", "team_id"],
        ondelete="RESTRICT",
    )

    op.drop_constraint("vision_player_game_stat_player_id_fkey", "vision_player_game_stat", type_="foreignkey")
    op.drop_constraint("vision_player_game_stat_team_id_fkey", "vision_player_game_stat", type_="foreignkey")
    op.drop_constraint("vision_player_game_stat_fixture_id_fkey", "vision_player_game_stat", type_="foreignkey")
    op.create_foreign_key(
        "fk_vision_player_game_stat_fixture",
        "vision_player_game_stat",
        "vision_fixture",
        ["fixture_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_vision_player_game_stat_lineup",
        "vision_player_game_stat",
        "vision_fixture_lineup",
        ["fixture_id", "team_id", "player_id"],
        ["fixture_id", "team_id", "player_id"],
        ondelete="RESTRICT",
    )

    op.add_column(
        "vision_team_game_stat",
        sa.Column("source_id", sa.UUID(), sa.ForeignKey("vision_source.id", ondelete="RESTRICT"), nullable=True),
    )
    op.add_column(
        "vision_team_game_stat",
        sa.Column("coverage_status", sa.String(32), nullable=False, server_default="available"),
    )
    op.add_column(
        "vision_team_game_stat",
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.add_column(
        "vision_player_game_stat",
        sa.Column("source_id", sa.UUID(), sa.ForeignKey("vision_source.id", ondelete="RESTRICT"), nullable=True),
    )
    op.add_column(
        "vision_player_game_stat",
        sa.Column("coverage_status", sa.String(32), nullable=False, server_default="available"),
    )
    op.add_column(
        "vision_player_game_stat",
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )

    op.create_check_constraint(
        "ck_vision_team_optional_counts",
        "vision_team_game_stat",
        "(offensive_rebounds IS NULL OR offensive_rebounds >= 0)"
        " AND (defensive_rebounds IS NULL OR defensive_rebounds >= 0)"
        " AND (total_rebounds IS NULL OR total_rebounds >= 0)"
        " AND (assists IS NULL OR assists >= 0)"
        " AND (steals IS NULL OR steals >= 0)"
        " AND (blocks IS NULL OR blocks >= 0)"
        " AND (turnovers IS NULL OR turnovers >= 0)"
        " AND (fouls IS NULL OR fouls >= 0)",
    )
    op.create_check_constraint(
        "ck_vision_team_rebounds",
        "vision_team_game_stat",
        "offensive_rebounds IS NULL OR defensive_rebounds IS NULL OR total_rebounds IS NULL"
        " OR offensive_rebounds + defensive_rebounds = total_rebounds",
    )
    op.create_check_constraint(
        "ck_vision_team_coverage",
        "vision_team_game_stat",
        "coverage_status IN ('available','unverified','unavailable')",
    )
    op.create_check_constraint(
        "ck_vision_player_optional_counts",
        "vision_player_game_stat",
        "(points IS NULL OR points >= 0)"
        " AND (offensive_rebounds IS NULL OR offensive_rebounds >= 0)"
        " AND (defensive_rebounds IS NULL OR defensive_rebounds >= 0)"
        " AND (total_rebounds IS NULL OR total_rebounds >= 0)"
        " AND (assists IS NULL OR assists >= 0)"
        " AND (steals IS NULL OR steals >= 0)"
        " AND (blocks IS NULL OR blocks >= 0)"
        " AND (turnovers IS NULL OR turnovers >= 0)"
        " AND (fouls IS NULL OR fouls >= 0)",
    )
    op.create_check_constraint(
        "ck_vision_player_shooting",
        "vision_player_game_stat",
        "(field_goals_made IS NULL OR field_goals_attempted IS NULL OR field_goals_made <= field_goals_attempted)"
        " AND (three_pointers_made IS NULL OR three_pointers_attempted IS NULL OR three_pointers_made <= three_pointers_attempted)"
        " AND (free_throws_made IS NULL OR free_throws_attempted IS NULL OR free_throws_made <= free_throws_attempted)",
    )
    op.create_check_constraint(
        "ck_vision_player_rebounds",
        "vision_player_game_stat",
        "offensive_rebounds IS NULL OR defensive_rebounds IS NULL OR total_rebounds IS NULL"
        " OR offensive_rebounds + defensive_rebounds = total_rebounds",
    )
    op.create_check_constraint(
        "ck_vision_player_coverage",
        "vision_player_game_stat",
        "coverage_status IN ('available','unverified','unavailable')",
    )

    op.drop_constraint("uq_vision_apply_dataset_key", "vision_apply_audit", type_="unique")
    op.alter_column("vision_apply_audit", "idempotency_key", existing_type=sa.String(255), nullable=False)
    op.create_unique_constraint(
        "uq_vision_apply_dataset_key",
        "vision_apply_audit",
        ["dataset_id", "idempotency_key"],
    )

    op.execute(
        """
        CREATE FUNCTION vision_validate_fixture_participants()
        RETURNS trigger AS $$
        DECLARE
            fixture_id_value uuid;
            fixture_home uuid;
            fixture_away uuid;
            participant_count integer;
            home_count integer;
            away_count integer;
        BEGIN
            IF TG_TABLE_NAME = 'vision_fixture_participant' THEN
                fixture_id_value := COALESCE(NEW.fixture_id, OLD.fixture_id);
            ELSE
                fixture_id_value := NEW.id;
            END IF;

            SELECT home_team_id, away_team_id
            INTO fixture_home, fixture_away
            FROM vision_fixture
            WHERE id = fixture_id_value;

            IF NOT FOUND THEN
                RETURN NULL;
            END IF;

            SELECT count(*),
                   count(*) FILTER (WHERE side = 'home'),
                   count(*) FILTER (WHERE side = 'away')
            INTO participant_count, home_count, away_count
            FROM vision_fixture_participant
            WHERE fixture_id = fixture_id_value;

            IF participant_count <> 2 OR home_count <> 1 OR away_count <> 1 THEN
                RAISE EXCEPTION 'fixture % requires exactly one home and one away participant',
                    fixture_id_value;
            END IF;

            IF NOT EXISTS (
                SELECT 1 FROM vision_fixture_participant
                WHERE fixture_id = fixture_id_value AND side = 'home' AND team_id = fixture_home
            ) OR NOT EXISTS (
                SELECT 1 FROM vision_fixture_participant
                WHERE fixture_id = fixture_id_value AND side = 'away' AND team_id = fixture_away
            ) OR fixture_home = fixture_away THEN
                RAISE EXCEPTION 'fixture % participants do not exactly match home and away teams',
                    fixture_id_value;
            END IF;

            RETURN NULL;
        END;
        $$ LANGUAGE plpgsql
        """
    )
    op.execute(
        """
        CREATE CONSTRAINT TRIGGER trg_vision_fixture_participants
        AFTER INSERT OR UPDATE OF home_team_id, away_team_id ON vision_fixture
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW EXECUTE FUNCTION vision_validate_fixture_participants()
        """
    )
    op.execute(
        """
        CREATE CONSTRAINT TRIGGER trg_vision_fixture_participant_rows
        AFTER INSERT OR UPDATE OR DELETE ON vision_fixture_participant
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW EXECUTE FUNCTION vision_validate_fixture_participants()
        """
    )

    op.execute(
        """
        CREATE FUNCTION vision_validate_fixture_result()
        RETURNS trigger AS $$
        DECLARE
            fixture_id_value uuid;
            fixture_status varchar;
            result_exists boolean;
            result_completed_at timestamptz;
            result_verification varchar;
        BEGIN
            IF TG_TABLE_NAME = 'vision_fixture' THEN
                fixture_id_value := NEW.id;
            ELSIF TG_TABLE_NAME = 'vision_fixture_result' THEN
                fixture_id_value := COALESCE(NEW.fixture_id, OLD.fixture_id);
            ELSE
                IF COALESCE(NEW.entity_type, OLD.entity_type) <> 'fixture_result' THEN
                    RETURN NULL;
                END IF;
                fixture_id_value := COALESCE(NEW.entity_id, OLD.entity_id);
            END IF;

            SELECT status INTO fixture_status
            FROM vision_fixture
            WHERE id = fixture_id_value;

            IF NOT FOUND THEN
                RETURN NULL;
            END IF;

            SELECT EXISTS(
                SELECT 1 FROM vision_fixture_result WHERE fixture_id = fixture_id_value
            ) INTO result_exists;

            IF fixture_status = 'completed' THEN
                IF NOT result_exists THEN
                    RAISE EXCEPTION 'completed fixture % requires a result', fixture_id_value;
                END IF;
                SELECT completed_at, verification_status
                INTO result_completed_at, result_verification
                FROM vision_fixture_result
                WHERE fixture_id = fixture_id_value;
                IF result_completed_at IS NULL THEN
                    RAISE EXCEPTION 'completed fixture % result requires completed_at', fixture_id_value;
                END IF;
                IF result_verification <> 'verified' THEN
                    RAISE EXCEPTION 'completed fixture % result must be verified', fixture_id_value;
                END IF;
                IF NOT EXISTS (
                    SELECT 1 FROM vision_source_lineage
                    WHERE entity_type = 'fixture_result'
                      AND entity_id = fixture_id_value
                      AND verification_status = 'verified'
                ) THEN
                    RAISE EXCEPTION 'verified fixture result % requires source lineage evidence', fixture_id_value;
                END IF;
            ELSIF result_exists THEN
                RAISE EXCEPTION 'non-completed fixture % cannot retain a result', fixture_id_value;
            END IF;

            RETURN NULL;
        END;
        $$ LANGUAGE plpgsql
        """
    )
    op.execute(
        """
        CREATE CONSTRAINT TRIGGER trg_vision_fixture_result_status
        AFTER INSERT OR UPDATE OF status ON vision_fixture
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW EXECUTE FUNCTION vision_validate_fixture_result()
        """
    )
    op.execute(
        """
        CREATE CONSTRAINT TRIGGER trg_vision_fixture_result_rows
        AFTER INSERT OR UPDATE OR DELETE ON vision_fixture_result
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW EXECUTE FUNCTION vision_validate_fixture_result()
        """
    )
    op.execute(
        """
        CREATE CONSTRAINT TRIGGER trg_vision_fixture_result_lineage
        AFTER INSERT OR UPDATE OR DELETE ON vision_source_lineage
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW EXECUTE FUNCTION vision_validate_fixture_result()
        """
    )

    op.execute(
        """
        CREATE FUNCTION vision_validate_fixture_periods()
        RETURNS trigger AS $$
        DECLARE
            fixture_id_value uuid;
            period_count integer;
            quarter_count integer;
            overtime_count integer;
            period_home_total integer;
            period_away_total integer;
            result_home integer;
            result_away integer;
            result_overtime boolean;
        BEGIN
            IF TG_TABLE_NAME = 'vision_fixture_period' THEN
                fixture_id_value := COALESCE(NEW.fixture_id, OLD.fixture_id);
            ELSE
                fixture_id_value := COALESCE(NEW.fixture_id, OLD.fixture_id);
            END IF;

            SELECT count(*),
                   count(*) FILTER (WHERE period_type = 'quarter'),
                   count(*) FILTER (WHERE period_type = 'overtime'),
                   coalesce(sum(home_score), 0),
                   coalesce(sum(away_score), 0)
            INTO period_count, quarter_count, overtime_count, period_home_total, period_away_total
            FROM vision_fixture_period
            WHERE fixture_id = fixture_id_value;

            IF period_count = 0 THEN
                RETURN NULL;
            END IF;

            SELECT home_score, away_score, went_to_overtime
            INTO result_home, result_away, result_overtime
            FROM vision_fixture_result
            WHERE fixture_id = fixture_id_value;

            IF NOT FOUND THEN
                RAISE EXCEPTION 'fixture period % requires a fixture result', fixture_id_value;
            END IF;

            IF result_overtime THEN
                IF quarter_count <> 4 OR overtime_count < 1 THEN
                    RAISE EXCEPTION 'overtime fixture % requires four quarters and an overtime period',
                        fixture_id_value;
                END IF;
            ELSE
                IF quarter_count <> 4 OR overtime_count <> 0 THEN
                    RAISE EXCEPTION 'non-overtime fixture % requires exactly four quarters',
                        fixture_id_value;
                END IF;
            END IF;

            IF period_home_total <> result_home OR period_away_total <> result_away THEN
                RAISE EXCEPTION 'fixture period totals do not match result for fixture %',
                    fixture_id_value;
            END IF;

            RETURN NULL;
        END;
        $$ LANGUAGE plpgsql
        """
    )
    op.execute(
        """
        CREATE CONSTRAINT TRIGGER trg_vision_fixture_period_rows
        AFTER INSERT OR UPDATE OR DELETE ON vision_fixture_period
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW EXECUTE FUNCTION vision_validate_fixture_periods()
        """
    )
    op.execute(
        """
        CREATE CONSTRAINT TRIGGER trg_vision_fixture_period_result
        AFTER UPDATE OF home_score, away_score, went_to_overtime ON vision_fixture_result
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW EXECUTE FUNCTION vision_validate_fixture_periods()
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_vision_fixture_period_result ON vision_fixture_result")
    op.execute("DROP TRIGGER IF EXISTS trg_vision_fixture_period_rows ON vision_fixture_period")
    op.execute("DROP FUNCTION IF EXISTS vision_validate_fixture_periods()")
    op.execute("DROP TRIGGER IF EXISTS trg_vision_fixture_result_lineage ON vision_source_lineage")
    op.execute("DROP TRIGGER IF EXISTS trg_vision_fixture_result_rows ON vision_fixture_result")
    op.execute("DROP TRIGGER IF EXISTS trg_vision_fixture_result_status ON vision_fixture")
    op.execute("DROP FUNCTION IF EXISTS vision_validate_fixture_result()")
    op.execute("DROP TRIGGER IF EXISTS trg_vision_fixture_participant_rows ON vision_fixture_participant")
    op.execute("DROP TRIGGER IF EXISTS trg_vision_fixture_participants ON vision_fixture")
    op.execute("DROP FUNCTION IF EXISTS vision_validate_fixture_participants()")

    op.drop_constraint("uq_vision_apply_dataset_key", "vision_apply_audit", type_="unique")
    op.alter_column("vision_apply_audit", "idempotency_key", existing_type=sa.String(255), nullable=True)
    op.create_unique_constraint(
        "uq_vision_apply_dataset_key",
        "vision_apply_audit",
        ["dataset_id", "idempotency_key"],
    )

    op.drop_constraint("ck_vision_player_coverage", "vision_player_game_stat", type_="check")
    op.drop_constraint("ck_vision_player_rebounds", "vision_player_game_stat", type_="check")
    op.drop_constraint("ck_vision_player_shooting", "vision_player_game_stat", type_="check")
    op.drop_constraint("ck_vision_player_optional_counts", "vision_player_game_stat", type_="check")
    op.drop_constraint("ck_vision_team_coverage", "vision_team_game_stat", type_="check")
    op.drop_constraint("ck_vision_team_rebounds", "vision_team_game_stat", type_="check")
    op.drop_constraint("ck_vision_team_optional_counts", "vision_team_game_stat", type_="check")
    op.drop_column("vision_player_game_stat", "created_at")
    op.drop_column("vision_player_game_stat", "coverage_status")
    op.drop_column("vision_player_game_stat", "source_id")
    op.drop_column("vision_team_game_stat", "created_at")
    op.drop_column("vision_team_game_stat", "coverage_status")
    op.drop_column("vision_team_game_stat", "source_id")

    op.drop_constraint("fk_vision_player_game_stat_lineup", "vision_player_game_stat", type_="foreignkey")
    op.drop_constraint("fk_vision_player_game_stat_fixture", "vision_player_game_stat", type_="foreignkey")
    op.create_foreign_key(
        "vision_player_game_stat_fixture_id_fkey",
        "vision_player_game_stat",
        "vision_fixture",
        ["fixture_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "vision_player_game_stat_team_id_fkey",
        "vision_player_game_stat",
        "vision_team",
        ["team_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_foreign_key(
        "vision_player_game_stat_player_id_fkey",
        "vision_player_game_stat",
        "vision_player",
        ["player_id"],
        ["id"],
        ondelete="RESTRICT",
    )

    op.drop_constraint("fk_vision_team_game_stat_participant", "vision_team_game_stat", type_="foreignkey")
    op.drop_constraint("fk_vision_team_game_stat_fixture", "vision_team_game_stat", type_="foreignkey")
    op.create_foreign_key(
        "vision_team_game_stat_fixture_id_fkey",
        "vision_team_game_stat",
        "vision_fixture",
        ["fixture_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "vision_team_game_stat_team_id_fkey",
        "vision_team_game_stat",
        "vision_team",
        ["team_id"],
        ["id"],
        ondelete="RESTRICT",
    )

    op.drop_constraint("ck_vision_raw_state", "vision_raw_import", type_="check")
    op.create_check_constraint(
        "ck_vision_raw_state",
        "vision_raw_import",
        "state IN ('received','parsing','staged','applied','failed')",
    )

    op.drop_index("uq_vision_player_alias_source_null", table_name="vision_player_alias")
    op.drop_index("uq_vision_team_alias_source_null", table_name="vision_team_alias")
    op.drop_constraint("fk_vision_player_alias_source", "vision_player_alias", type_="foreignkey")
    op.drop_constraint("fk_vision_team_alias_source", "vision_team_alias", type_="foreignkey")

    op.execute("DROP INDEX IF EXISTS uq_vision_season_alias_source_null")
    op.execute("DROP INDEX IF EXISTS uq_vision_competition_alias_source_null")
    op.execute("DROP TABLE IF EXISTS vision_season_alias")
    op.execute("DROP TABLE IF EXISTS vision_competition_alias")

    op.drop_table("vision_correction")
    op.drop_table("vision_canonical_revision")
    op.drop_table("vision_apply_operation")
    op.drop_table("vision_source_lineage")
    op.drop_table("vision_reconciliation_decision")
    op.drop_table("vision_import_item")
    op.execute("DROP TABLE IF EXISTS vision_storage_orphan")
    op.drop_table("vision_fixture_lineup")
    op.drop_table("vision_fixture_period")
    op.drop_table("vision_fixture_participant")
    op.drop_table("vision_source")
