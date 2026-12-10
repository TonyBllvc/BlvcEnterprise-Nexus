from datetime import datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


def parse_datetime(value: object) -> object:
    if isinstance(value, str):
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    return value


class Source(StrictModel):
    id: str
    source_type: str
    name: str
    url: str | None = None
    publisher: str | None = None
    published_at: datetime | None = None
    retrieved_at: datetime | None = None
    verification_status: Literal["unverified", "verified"] = "unverified"
    reliability_level: str | None = None

    @field_validator("published_at", "retrieved_at", mode="before")
    @classmethod
    def parse_source_datetime(cls, value: object) -> object:
        return parse_datetime(value)

    @field_validator("published_at", "retrieved_at")
    @classmethod
    def timezone_aware_source(cls, value: datetime | None) -> datetime | None:
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("timestamps must be timezone-aware")
        return value


class FixtureResult(StrictModel):
    home_score: int = Field(ge=0)
    away_score: int = Field(ge=0)
    period_scores: dict[str, list[int]] | None = None
    went_to_overtime: bool
    completed_at: datetime | None = None
    verification_status: Literal["unverified", "verified"]

    @field_validator("completed_at", mode="before")
    @classmethod
    def parse_completed_at(cls, value: object) -> object:
        return parse_datetime(value)

    @field_validator("completed_at")
    @classmethod
    def timezone_aware_completed(cls, value: datetime | None) -> datetime | None:
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("timestamps must be timezone-aware")
        return value

    @model_validator(mode="after")
    def validate_periods(self) -> "FixtureResult":
        if self.period_scores is not None:
            home = self.period_scores.get("home")
            away = self.period_scores.get("away")
            if home is None or away is None or len(home) != len(away):
                raise ValueError("period_scores home and away arrays must have equal lengths")
            if any(score < 0 for score in home + away):
                raise ValueError("period scores must be non-negative")
            if not self.went_to_overtime and len(home) != 4:
                raise ValueError("non-overtime fixtures require four periods")
            if self.went_to_overtime and len(home) <= 4:
                raise ValueError("overtime fixtures require at least one overtime period")
        return self


class TeamStatistics(StrictModel):
    field_goals_made: int = Field(ge=0)
    field_goals_attempted: int = Field(ge=0)
    three_pointers_made: int = Field(ge=0)
    three_pointers_attempted: int = Field(ge=0)
    free_throws_made: int = Field(ge=0)
    free_throws_attempted: int = Field(ge=0)
    offensive_rebounds: int | None = Field(default=None, ge=0)
    defensive_rebounds: int | None = Field(default=None, ge=0)
    total_rebounds: int | None = Field(default=None, ge=0)
    assists: int | None = Field(default=None, ge=0)
    steals: int | None = Field(default=None, ge=0)
    blocks: int | None = Field(default=None, ge=0)
    turnovers: int | None = Field(default=None, ge=0)
    fouls: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def validate_shooting(self) -> "TeamStatistics":
        for made, attempted, name in (
            (self.field_goals_made, self.field_goals_attempted, "field goals"),
            (self.three_pointers_made, self.three_pointers_attempted, "three-pointers"),
            (self.free_throws_made, self.free_throws_attempted, "free throws"),
        ):
            if made > attempted:
                raise ValueError(f"{name} made cannot exceed attempted")
        return self


class PlayerStatistics(StrictModel):
    player_id: str
    team_id: str
    lineup_status: Literal["available", "unverified", "unavailable"] = "unverified"
    minutes: Decimal | None = Field(default=None, ge=0)
    points: int | None = Field(default=None, ge=0)
    field_goals_made: int | None = Field(default=None, ge=0)
    field_goals_attempted: int | None = Field(default=None, ge=0)
    three_pointers_made: int | None = Field(default=None, ge=0)
    three_pointers_attempted: int | None = Field(default=None, ge=0)
    free_throws_made: int | None = Field(default=None, ge=0)
    free_throws_attempted: int | None = Field(default=None, ge=0)
    offensive_rebounds: int | None = Field(default=None, ge=0)
    defensive_rebounds: int | None = Field(default=None, ge=0)
    total_rebounds: int | None = Field(default=None, ge=0)
    assists: int | None = Field(default=None, ge=0)
    steals: int | None = Field(default=None, ge=0)
    blocks: int | None = Field(default=None, ge=0)
    turnovers: int | None = Field(default=None, ge=0)
    fouls: int | None = Field(default=None, ge=0)

    @field_validator("minutes", mode="before")
    @classmethod
    def parse_minutes(cls, value: object) -> object:
        if isinstance(value, (int, float, str)):
            return Decimal(str(value))
        return value

    @model_validator(mode="after")
    def validate_shooting(self) -> "PlayerStatistics":
        if self.lineup_status != "available":
            raise ValueError("player lineup evidence must be available")
        for made, attempted, name in (
            (self.field_goals_made, self.field_goals_attempted, "field goals"),
            (self.three_pointers_made, self.three_pointers_attempted, "three-pointers"),
            (self.free_throws_made, self.free_throws_attempted, "free throws"),
        ):
            if made is not None and attempted is not None and made > attempted:
                raise ValueError(f"{name} made cannot exceed attempted")
        return self


class HistoricalFixture(StrictModel):
    id: str
    scheduled_at: datetime
    home_team_id: str
    away_team_id: str
    status: Literal["scheduled", "delayed", "postponed", "in_progress", "suspended", "completed", "cancelled"]
    actual_result: FixtureResult | None = None
    team_statistics: dict[str, TeamStatistics] | None = None
    player_statistics: list[PlayerStatistics] | None = None
    source_ids: list[str] = Field(default_factory=list)

    @field_validator("scheduled_at", mode="before")
    @classmethod
    def parse_scheduled_at(cls, value: object) -> object:
        return parse_datetime(value)

    @field_validator("scheduled_at")
    @classmethod
    def timezone_aware_scheduled(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("timestamps must be timezone-aware")
        return value

    @model_validator(mode="after")
    def validate_team_result_context(self) -> "HistoricalFixture":
        if self.home_team_id == self.away_team_id:
            raise ValueError("home and away team IDs must be distinct")
        if self.status == "completed" and self.actual_result is None:
            raise ValueError("completed fixtures require an actual_result")
        if self.status != "completed" and self.actual_result is not None:
            raise ValueError("scheduled or incomplete fixtures cannot contain an actual_result")
        if self.player_statistics is not None:
            valid_team_ids = {self.home_team_id, self.away_team_id}
            if any(item.team_id not in valid_team_ids for item in self.player_statistics):
                raise ValueError("player statistics team must be a fixture participant")
        return self


class HistoricalResultsEnvelope(StrictModel):
    schema_version: str
    dataset_id: str
    dataset_type: Literal["historical_results"]
    source_type: str
    created_at: datetime
    data_as_of: datetime
    league_id: str
    season_id: str
    sources: list[Source] = Field(default_factory=list)
    fixtures: list[HistoricalFixture]

    @field_validator("created_at", "data_as_of", mode="before")
    @classmethod
    def parse_dataset_datetime(cls, value: object) -> object:
        return parse_datetime(value)

    @field_validator("created_at", "data_as_of")
    @classmethod
    def timezone_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("timestamps must be timezone-aware")
        return value

    @field_validator("schema_version")
    @classmethod
    def supported_schema(cls, value: str) -> str:
        if value != "1.0.0":
            raise ValueError("unsupported schema_version")
        return value


class QuarantineItem(StrictModel):
    record_id: str
    pointer: str
    submitted_value: object | None = None
    validation_code: str
    message: str


class QualityReport(StrictModel):
    received_records: int
    valid_records: int
    quarantined_records: int
    completeness: str
    errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
