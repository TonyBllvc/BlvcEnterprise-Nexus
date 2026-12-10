from uuid import UUID, uuid4
from sqlalchemy import Boolean, DateTime, ForeignKey, ForeignKeyConstraint, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from nexus.infrastructure.db.base import Base


class Competition(Base):
    __tablename__ = "vision_competition"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    external_id: Mapped[str] = mapped_column(String(255), unique=True)
    name: Mapped[str] = mapped_column(String(255))


class CompetitionAlias(Base):
    __tablename__ = "vision_competition_alias"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    competition_id: Mapped[UUID] = mapped_column(ForeignKey("vision_competition.id"))
    alias: Mapped[str] = mapped_column(String(255))
    source_id: Mapped[str | None] = mapped_column(ForeignKey("vision_source.source_key"), nullable=True)


class Season(Base):
    __tablename__ = "vision_season"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    competition_id: Mapped[UUID] = mapped_column(ForeignKey("vision_competition.id"))
    external_id: Mapped[str] = mapped_column(String(255))
    name: Mapped[str] = mapped_column(String(255))
    __table_args__ = (UniqueConstraint("competition_id", "external_id", name="uq_vision_season_competition_external"),)


class SeasonAlias(Base):
    __tablename__ = "vision_season_alias"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    season_id: Mapped[UUID] = mapped_column(ForeignKey("vision_season.id"))
    alias: Mapped[str] = mapped_column(String(255))
    source_id: Mapped[str | None] = mapped_column(ForeignKey("vision_source.source_key"), nullable=True)


class Team(Base):
    __tablename__ = "vision_team"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    external_id: Mapped[str] = mapped_column(String(255), unique=True)
    name: Mapped[str] = mapped_column(String(255))


class TeamAlias(Base):
    __tablename__ = "vision_team_alias"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    team_id: Mapped[UUID] = mapped_column(ForeignKey("vision_team.id"))
    alias: Mapped[str] = mapped_column(String(255))
    source_id: Mapped[str | None] = mapped_column(ForeignKey("vision_source.source_key"), nullable=True)


class Player(Base):
    __tablename__ = "vision_player"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    external_id: Mapped[str] = mapped_column(String(255), unique=True)
    name: Mapped[str] = mapped_column(String(255))


class PlayerAlias(Base):
    __tablename__ = "vision_player_alias"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    player_id: Mapped[UUID] = mapped_column(ForeignKey("vision_player.id"))
    alias: Mapped[str] = mapped_column(String(255))
    source_id: Mapped[str | None] = mapped_column(ForeignKey("vision_source.source_key"), nullable=True)


class Source(Base):
    __tablename__ = "vision_source"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    source_key: Mapped[str] = mapped_column(String(255), unique=True)
    source_type: Mapped[str] = mapped_column(String(64))
    name: Mapped[str] = mapped_column(String(255))
    url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    publisher: Mapped[str | None] = mapped_column(String(255), nullable=True)
    published_at: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)
    retrieved_at: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)
    verification_status: Mapped[str] = mapped_column(String(32))
    reliability_level: Mapped[str | None] = mapped_column(String(64), nullable=True)


class Fixture(Base):
    __tablename__ = "vision_fixture"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    season_id: Mapped[UUID] = mapped_column(ForeignKey("vision_season.id"))
    external_id: Mapped[str] = mapped_column(String(255))
    home_team_id: Mapped[UUID] = mapped_column(ForeignKey("vision_team.id"))
    away_team_id: Mapped[UUID] = mapped_column(ForeignKey("vision_team.id"))
    scheduled_at: Mapped[object] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(32))


class FixtureParticipant(Base):
    __tablename__ = "vision_fixture_participant"
    fixture_id: Mapped[UUID] = mapped_column(ForeignKey("vision_fixture.id"), primary_key=True)
    team_id: Mapped[UUID] = mapped_column(ForeignKey("vision_team.id"), primary_key=True)
    side: Mapped[str] = mapped_column(String(16))


class FixturePeriod(Base):
    __tablename__ = "vision_fixture_period"
    fixture_id: Mapped[UUID] = mapped_column(ForeignKey("vision_fixture.id"), primary_key=True)
    period_number: Mapped[int] = mapped_column(Integer, primary_key=True)
    period_type: Mapped[str] = mapped_column(String(16))
    home_score: Mapped[int] = mapped_column(Integer)
    away_score: Mapped[int] = mapped_column(Integer)
    source_id: Mapped[UUID | None] = mapped_column(ForeignKey("vision_source.id"), nullable=True)


class FixtureResult(Base):
    __tablename__ = "vision_fixture_result"
    fixture_id: Mapped[UUID] = mapped_column(ForeignKey("vision_fixture.id"), primary_key=True)
    home_score: Mapped[int] = mapped_column(Integer)
    away_score: Mapped[int] = mapped_column(Integer)
    went_to_overtime: Mapped[bool] = mapped_column(Boolean)
    completed_at: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)
    verification_status: Mapped[str] = mapped_column(String(32))
    source_ids: Mapped[list] = mapped_column(JSONB, default=list)


class FixtureLineup(Base):
    __tablename__ = "vision_fixture_lineup"
    __table_args__ = (
        ForeignKeyConstraint(
            ("fixture_id", "team_id"),
            ("vision_fixture_participant.fixture_id", "vision_fixture_participant.team_id"),
            name="fk_vision_fixture_lineup_participant",
        ),
    )
    fixture_id: Mapped[UUID] = mapped_column(ForeignKey("vision_fixture.id"), primary_key=True)
    team_id: Mapped[UUID] = mapped_column(primary_key=True)
    player_id: Mapped[UUID] = mapped_column(ForeignKey("vision_player.id"), primary_key=True)
    source_id: Mapped[UUID | None] = mapped_column(ForeignKey("vision_source.id"), nullable=True)
    coverage_status: Mapped[str] = mapped_column(String(32))


class TeamGameStat(Base):
    __tablename__ = "vision_team_game_stat"
    __table_args__ = (
        ForeignKeyConstraint(
            ("fixture_id", "team_id"),
            ("vision_fixture_participant.fixture_id", "vision_fixture_participant.team_id"),
            name="fk_vision_team_game_stat_participant",
        ),
    )
    fixture_id: Mapped[UUID] = mapped_column(ForeignKey("vision_fixture.id"), primary_key=True)
    team_id: Mapped[UUID] = mapped_column(primary_key=True)
    field_goals_made: Mapped[int] = mapped_column(Integer)
    field_goals_attempted: Mapped[int] = mapped_column(Integer)
    three_pointers_made: Mapped[int] = mapped_column(Integer)
    three_pointers_attempted: Mapped[int] = mapped_column(Integer)
    free_throws_made: Mapped[int] = mapped_column(Integer)
    free_throws_attempted: Mapped[int] = mapped_column(Integer)
    offensive_rebounds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    defensive_rebounds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_rebounds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    assists: Mapped[int | None] = mapped_column(Integer, nullable=True)
    steals: Mapped[int | None] = mapped_column(Integer, nullable=True)
    blocks: Mapped[int | None] = mapped_column(Integer, nullable=True)
    turnovers: Mapped[int | None] = mapped_column(Integer, nullable=True)
    fouls: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_id: Mapped[UUID | None] = mapped_column(ForeignKey("vision_source.id"), nullable=True)
    coverage_status: Mapped[str] = mapped_column(String(32), default="available")


class PlayerGameStat(Base):
    __tablename__ = "vision_player_game_stat"
    __table_args__ = (
        ForeignKeyConstraint(
            ("fixture_id", "team_id", "player_id"),
            ("vision_fixture_lineup.fixture_id", "vision_fixture_lineup.team_id", "vision_fixture_lineup.player_id"),
            name="fk_vision_player_game_stat_lineup",
        ),
    )
    fixture_id: Mapped[UUID] = mapped_column(ForeignKey("vision_fixture.id"), primary_key=True)
    team_id: Mapped[UUID] = mapped_column(primary_key=True)
    player_id: Mapped[UUID] = mapped_column(primary_key=True)
    minutes: Mapped[object | None] = mapped_column(Numeric(5, 2), nullable=True)
    points: Mapped[int | None] = mapped_column(Integer, nullable=True)
    field_goals_made: Mapped[int | None] = mapped_column(Integer, nullable=True)
    field_goals_attempted: Mapped[int | None] = mapped_column(Integer, nullable=True)
    three_pointers_made: Mapped[int | None] = mapped_column(Integer, nullable=True)
    three_pointers_attempted: Mapped[int | None] = mapped_column(Integer, nullable=True)
    free_throws_made: Mapped[int | None] = mapped_column(Integer, nullable=True)
    free_throws_attempted: Mapped[int | None] = mapped_column(Integer, nullable=True)
    offensive_rebounds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    defensive_rebounds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_rebounds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    assists: Mapped[int | None] = mapped_column(Integer, nullable=True)
    steals: Mapped[int | None] = mapped_column(Integer, nullable=True)
    blocks: Mapped[int | None] = mapped_column(Integer, nullable=True)
    turnovers: Mapped[int | None] = mapped_column(Integer, nullable=True)
    fouls: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_id: Mapped[UUID | None] = mapped_column(ForeignKey("vision_source.id"), nullable=True)
    coverage_status: Mapped[str] = mapped_column(String(32), default="available")


class RawImport(Base):
    __tablename__ = "vision_raw_import"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    dataset_id: Mapped[str] = mapped_column(String(255), unique=True)
    schema_version: Mapped[str] = mapped_column(String(32))
    dataset_type: Mapped[str] = mapped_column(String(64))
    source_type: Mapped[str] = mapped_column(String(64))
    original_filename: Mapped[str] = mapped_column(String(255))
    storage_key: Mapped[str] = mapped_column(String(255), unique=True)
    sha256: Mapped[str] = mapped_column(String(64))
    byte_length: Mapped[int] = mapped_column(Integer)
    media_type: Mapped[str] = mapped_column(String(128))
    state: Mapped[str] = mapped_column(String(32))
    quality_report: Mapped[dict] = mapped_column(JSONB, default=dict)
    quarantine: Mapped[list] = mapped_column(JSONB, default=list)


class ImportItem(Base):
    __tablename__ = "vision_import_item"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    raw_import_id: Mapped[UUID] = mapped_column(ForeignKey("vision_raw_import.id"))
    item_type: Mapped[str] = mapped_column(String(64))
    record_identity: Mapped[str] = mapped_column(String(255))
    schema_version: Mapped[str] = mapped_column(String(32))
    validation_state: Mapped[str] = mapped_column(String(32))
    submitted_payload: Mapped[dict] = mapped_column(JSONB)
    candidate_payload: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    quarantine: Mapped[list] = mapped_column(JSONB, default=list)
    checkpoint: Mapped[str] = mapped_column(String(64), default="received")
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)


class StorageOrphan(Base):
    __tablename__ = "vision_storage_orphan"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    storage_key: Mapped[str] = mapped_column(String(255), unique=True)
    original_filename: Mapped[str | None] = mapped_column(String(255), nullable=True)
    sha256: Mapped[str] = mapped_column(String(64))
    byte_length: Mapped[int] = mapped_column(Integer)
    media_type: Mapped[str | None] = mapped_column(String(128), nullable=True)
    reason: Mapped[str] = mapped_column(String(64))
    state: Mapped[str] = mapped_column(String(32), default="pending")
    raw_import_id: Mapped[UUID | None] = mapped_column(ForeignKey("vision_raw_import.id"), nullable=True)
    reconciled_at: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ReconciliationDecision(Base):
    __tablename__ = "vision_reconciliation_decision"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    entity_type: Mapped[str] = mapped_column(String(64))
    submitted_identity: Mapped[str] = mapped_column(String(255))
    source_id: Mapped[str | None] = mapped_column(ForeignKey("vision_source.source_key"), nullable=True)
    context: Mapped[dict] = mapped_column(JSONB, default=dict)
    candidates: Mapped[list] = mapped_column(JSONB, default=list)
    decision_state: Mapped[str] = mapped_column(String(32))
    canonical_entity_type: Mapped[str | None] = mapped_column(String(64), nullable=True)
    canonical_entity_id: Mapped[UUID | None] = mapped_column(nullable=True)
    actor: Mapped[str | None] = mapped_column(String(255), nullable=True)
    decided_at: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)


class SourceLineage(Base):
    __tablename__ = "vision_source_lineage"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    source_id: Mapped[UUID] = mapped_column(ForeignKey("vision_source.id"))
    raw_import_id: Mapped[UUID] = mapped_column(ForeignKey("vision_raw_import.id"))
    import_item_id: Mapped[UUID | None] = mapped_column(ForeignKey("vision_import_item.id"), nullable=True)
    entity_type: Mapped[str] = mapped_column(String(64))
    entity_id: Mapped[UUID] = mapped_column()
    source_record_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    published_at: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)
    retrieved_at: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)
    verification_status: Mapped[str] = mapped_column(String(32))
    evidence: Mapped[dict] = mapped_column(JSONB, default=dict)


class ApplyOperation(Base):
    __tablename__ = "vision_apply_operation"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    raw_import_id: Mapped[UUID] = mapped_column(ForeignKey("vision_raw_import.id"))
    operation_key: Mapped[str] = mapped_column(String(255), unique=True)
    request_fingerprint: Mapped[str] = mapped_column(String(64), default="")
    state: Mapped[str] = mapped_column(String(32))
    result: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    recovery: Mapped[dict] = mapped_column(JSONB, default=dict)
    attempt_count: Mapped[int] = mapped_column(Integer, default=0)
    started_at: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)


class CanonicalRevision(Base):
    __tablename__ = "vision_canonical_revision"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    entity_type: Mapped[str] = mapped_column(String(64))
    entity_id: Mapped[UUID] = mapped_column()
    revision_number: Mapped[int] = mapped_column(Integer)
    change_type: Mapped[str] = mapped_column(String(32))
    before: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    after: Mapped[dict] = mapped_column(JSONB)
    raw_import_id: Mapped[UUID | None] = mapped_column(ForeignKey("vision_raw_import.id"), nullable=True)
    import_item_id: Mapped[UUID | None] = mapped_column(ForeignKey("vision_import_item.id"), nullable=True)
    actor: Mapped[str] = mapped_column(String(255))


class Correction(Base):
    __tablename__ = "vision_correction"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    target_entity_type: Mapped[str] = mapped_column(String(64))
    target_entity_id: Mapped[UUID] = mapped_column()
    field_path: Mapped[str] = mapped_column(String(255))
    old_value: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    new_value: Mapped[dict] = mapped_column(JSONB)
    reason: Mapped[str] = mapped_column(Text)
    raw_import_id: Mapped[UUID] = mapped_column(ForeignKey("vision_raw_import.id"))
    import_item_id: Mapped[UUID] = mapped_column(ForeignKey("vision_import_item.id"))
    actor: Mapped[str] = mapped_column(String(255))
    approved_at: Mapped[object] = mapped_column(DateTime(timezone=True))


class ApplyAudit(Base):
    __tablename__ = "vision_apply_audit"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    dataset_id: Mapped[str] = mapped_column(String(255))
    action: Mapped[str] = mapped_column(String(64))
    actor: Mapped[str] = mapped_column(String(255))
    idempotency_key: Mapped[str | None] = mapped_column(String(255), nullable=True)
