from uuid import UUID, uuid4
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from nexus.infrastructure.db.base import Base


class Competition(Base):
    __tablename__ = "vision_competition"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    external_id: Mapped[str] = mapped_column(String(255), unique=True)
    name: Mapped[str] = mapped_column(String(255))


class Season(Base):
    __tablename__ = "vision_season"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    competition_id: Mapped[UUID] = mapped_column(ForeignKey("vision_competition.id"))
    external_id: Mapped[str] = mapped_column(String(255))
    name: Mapped[str] = mapped_column(String(255))
    __table_args__ = (UniqueConstraint("competition_id", "external_id", name="uq_vision_season_competition_external"),)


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
    source_id: Mapped[str | None] = mapped_column(String(255), nullable=True)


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
    source_id: Mapped[str | None] = mapped_column(String(255), nullable=True)


class Fixture(Base):
    __tablename__ = "vision_fixture"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    season_id: Mapped[UUID] = mapped_column(ForeignKey("vision_season.id"))
    external_id: Mapped[str] = mapped_column(String(255))
    home_team_id: Mapped[UUID] = mapped_column(ForeignKey("vision_team.id"))
    away_team_id: Mapped[UUID] = mapped_column(ForeignKey("vision_team.id"))
    scheduled_at: Mapped[object] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(32))


class FixtureResult(Base):
    __tablename__ = "vision_fixture_result"
    fixture_id: Mapped[UUID] = mapped_column(ForeignKey("vision_fixture.id"), primary_key=True)
    home_score: Mapped[int] = mapped_column(Integer)
    away_score: Mapped[int] = mapped_column(Integer)
    went_to_overtime: Mapped[bool] = mapped_column(Boolean)
    completed_at: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)
    verification_status: Mapped[str] = mapped_column(String(32))
    source_ids: Mapped[list] = mapped_column(JSONB, default=list)


class TeamGameStat(Base):
    __tablename__ = "vision_team_game_stat"
    fixture_id: Mapped[UUID] = mapped_column(ForeignKey("vision_fixture.id"), primary_key=True)
    team_id: Mapped[UUID] = mapped_column(ForeignKey("vision_team.id"), primary_key=True)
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


class PlayerGameStat(Base):
    __tablename__ = "vision_player_game_stat"
    fixture_id: Mapped[UUID] = mapped_column(ForeignKey("vision_fixture.id"), primary_key=True)
    team_id: Mapped[UUID] = mapped_column(ForeignKey("vision_team.id"), primary_key=True)
    player_id: Mapped[UUID] = mapped_column(ForeignKey("vision_player.id"), primary_key=True)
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


class ApplyAudit(Base):
    __tablename__ = "vision_apply_audit"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    dataset_id: Mapped[str] = mapped_column(String(255))
    action: Mapped[str] = mapped_column(String(64))
    actor: Mapped[str] = mapped_column(String(255))
    idempotency_key: Mapped[str | None] = mapped_column(String(255), nullable=True)
