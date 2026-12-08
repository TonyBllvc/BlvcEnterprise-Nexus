import base64
import json
import logging
from uuid import uuid4
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from nexus.core.config import get_settings
from nexus.infrastructure.db.engine import SessionLocal
from nexus.souls.vision.auth import require_vision_apply_operator
from nexus.souls.vision.contracts import QualityReport, QuarantineItem
from nexus.souls.vision.models import (
    ApplyAudit,
    Competition,
    Fixture,
    FixtureResult,
    RawImport,
    Season,
    Team,
    TeamGameStat,
)
from nexus.souls.vision.service import parse_dataset, parse_filename
from nexus.souls.vision.storage import RawImportStorage

router = APIRouter(prefix="/api/v1/vision", tags=["BLVCVision"])
logger = logging.getLogger(__name__)


class ImportRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    filename: str
    media_type: str
    content_base64: str


class ImportReceipt(BaseModel):
    import_id: str
    dataset_id: str
    state: str
    sha256: str
    byte_length: int
    quality: QualityReport
    quarantine: list[QuarantineItem]


class ApplyRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    dataset_id: str
    confirmation: Literal["APPLY_CANONICAL"]
    idempotency_key: str | None = None


@router.post("/imports", response_model=ImportReceipt)
def submit_import(request: ImportRequest) -> ImportReceipt:
    try:
        filename = parse_filename(request.filename)
        if filename.lower().endswith(".json") and request.media_type != "application/json":
            raise HTTPException(status_code=415, detail={"code": "VALIDATION_FAILED", "message": "unsupported media type"})
        if filename.lower().endswith(".csv") and request.media_type not in ("text/csv", "application/csv"):
            raise HTTPException(status_code=415, detail={"code": "VALIDATION_FAILED", "message": "unsupported media type"})
        content = base64.b64decode(request.content_base64, validate=True)
        dataset, quality, quarantine = parse_dataset(content, filename)
        if dataset is None:
            raise HTTPException(status_code=422, detail={"code": "VALIDATION_FAILED", "message": "Dataset failed contract validation", "quarantine": [item.model_dump() for item in quarantine]})
        settings = get_settings()
        storage = RawImportStorage(settings.vision_raw_import_dir)
        storage_key, digest, byte_length = storage.write_atomic(filename, content)
        with SessionLocal.begin() as session:
            existing = session.scalar(select(RawImport).where(RawImport.dataset_id == dataset.dataset_id))
            if existing:
                storage.delete(storage_key)
                raise HTTPException(status_code=409, detail={"code": "DATA_CONFLICT", "message": "Dataset ID already received"})
            raw = RawImport(
                id=uuid4(),
                dataset_id=dataset.dataset_id,
                schema_version=dataset.schema_version,
                dataset_type=dataset.dataset_type,
                source_type=dataset.source_type,
                original_filename=filename,
                storage_key=storage_key,
                sha256=digest,
                byte_length=byte_length,
                media_type=request.media_type,
                state="staged",
                quality_report=quality.model_dump(),
                quarantine=[item.model_dump() for item in quarantine],
            )
            session.add(raw)
            session.flush()
            import_id = raw.id
        return ImportReceipt(import_id=str(import_id), dataset_id=dataset.dataset_id, state="staged", sha256=digest, byte_length=byte_length, quality=quality, quarantine=quarantine)
    except HTTPException:
        raise
    except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=422, detail={"code": "VALIDATION_FAILED", "message": str(exc)})
    except Exception:
        logger.exception("Raw import persistence failed")
        raise HTTPException(status_code=503, detail={"code": "SOURCE_UNAVAILABLE", "message": "Raw import could not be persisted"})


@router.get("/imports/{dataset_id}")
def get_import(dataset_id: str) -> dict:
    try:
        with SessionLocal() as session:
            raw = session.scalar(select(RawImport).where(RawImport.dataset_id == dataset_id))
            if raw is None:
                raise HTTPException(status_code=404, detail={"code": "VALIDATION_FAILED", "message": "Dataset not found"})
            return {"dataset_id": raw.dataset_id, "state": raw.state, "sha256": raw.sha256, "byte_length": raw.byte_length, "quality": raw.quality_report, "quarantine": raw.quarantine}
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=503, detail={"code": "SOURCE_UNAVAILABLE", "message": "Import metadata unavailable"})


@router.post("/apply")
def apply_import(request: ApplyRequest, actor: str = Depends(require_vision_apply_operator)) -> dict:
    try:
        with SessionLocal.begin() as session:
            audit = session.scalar(select(ApplyAudit).where(
                ApplyAudit.dataset_id == request.dataset_id,
                ApplyAudit.idempotency_key == request.idempotency_key,
            ))
            if audit:
                raise HTTPException(status_code=409, detail={"code": "DATA_CONFLICT", "message": "Dataset apply replay conflict"})
            raw = session.scalar(select(RawImport).where(RawImport.dataset_id == request.dataset_id).with_for_update())
            if raw is None:
                raise HTTPException(status_code=404, detail={"code": "VALIDATION_FAILED", "message": "Dataset not found"})
            if raw.state == "applied":
                raise HTTPException(status_code=409, detail={"code": "DATA_CONFLICT", "message": "Dataset already applied"})
            settings = get_settings()
            content = RawImportStorage(settings.vision_raw_import_dir).read(raw.storage_key)
            dataset, quality, quarantine = parse_dataset(content, raw.original_filename)
            if dataset is None or quarantine:
                raw.state = "failed"
                raise HTTPException(status_code=422, detail={"code": "VALIDATION_FAILED", "message": "Dataset cannot be applied"})
            competition = session.scalar(select(Competition).where(Competition.external_id == dataset.league_id))
            if competition is None:
                competition = Competition(external_id=dataset.league_id, name=dataset.league_id)
                session.add(competition)
                session.flush()
            season = session.scalar(select(Season).where(Season.competition_id == competition.id, Season.external_id == dataset.season_id))
            if season is None:
                season = Season(competition_id=competition.id, external_id=dataset.season_id, name=dataset.season_id)
                session.add(season)
                session.flush()
            for fixture in dataset.fixtures:
                home = session.scalar(select(Team).where(Team.external_id == fixture.home_team_id))
                if home is None:
                    home = Team(external_id=fixture.home_team_id, name=fixture.home_team_id)
                    session.add(home)
                    session.flush()
                away = session.scalar(select(Team).where(Team.external_id == fixture.away_team_id))
                if away is None:
                    away = Team(external_id=fixture.away_team_id, name=fixture.away_team_id)
                    session.add(away)
                    session.flush()
                existing = session.scalar(select(Fixture).where(Fixture.season_id == season.id, Fixture.external_id == fixture.id))
                if existing is None:
                    existing = Fixture(season_id=season.id, external_id=fixture.id, home_team_id=home.id, away_team_id=away.id, scheduled_at=fixture.scheduled_at, status=fixture.status)
                    session.add(existing)
                    session.flush()
                if fixture.actual_result is not None:
                    result = session.scalar(select(FixtureResult).where(FixtureResult.fixture_id == existing.id))
                    if result is None:
                        session.add(FixtureResult(
                            fixture_id=existing.id,
                            home_score=fixture.actual_result.home_score,
                            away_score=fixture.actual_result.away_score,
                            went_to_overtime=fixture.actual_result.went_to_overtime,
                            completed_at=fixture.actual_result.completed_at,
                            verification_status=fixture.actual_result.verification_status,
                            source_ids=fixture.source_ids,
                        ))
                if fixture.team_statistics:
                    for side, team_id in (("home", home.id), ("away", away.id)):
                        stats = fixture.team_statistics.get(side)
                        if stats is None:
                            continue
                        existing_stats = session.scalar(select(TeamGameStat).where(
                            TeamGameStat.fixture_id == existing.id,
                            TeamGameStat.team_id == team_id,
                        ))
                        if existing_stats is None:
                            session.add(TeamGameStat(
                                fixture_id=existing.id,
                                team_id=team_id,
                                field_goals_made=stats.field_goals_made,
                                field_goals_attempted=stats.field_goals_attempted,
                                three_pointers_made=stats.three_pointers_made,
                                three_pointers_attempted=stats.three_pointers_attempted,
                                free_throws_made=stats.free_throws_made,
                                free_throws_attempted=stats.free_throws_attempted,
                                offensive_rebounds=stats.offensive_rebounds,
                                defensive_rebounds=stats.defensive_rebounds,
                                total_rebounds=stats.total_rebounds,
                                assists=stats.assists,
                                steals=stats.steals,
                                blocks=stats.blocks,
                                turnovers=stats.turnovers,
                                fouls=stats.fouls,
                            ))
            raw.state = "applied"
            raw.quality_report = quality.model_dump()
            session.add(ApplyAudit(dataset_id=request.dataset_id, action="canonical_apply", actor=actor, idempotency_key=request.idempotency_key))
        return {"dataset_id": request.dataset_id, "state": "applied", "audit_actor": actor}
    except HTTPException:
        raise
    except IntegrityError:
        raise HTTPException(status_code=409, detail={"code": "DATA_CONFLICT", "message": "Canonical apply conflicts with existing data"})
    except Exception:
        raise HTTPException(status_code=503, detail={"code": "SOURCE_UNAVAILABLE", "message": "Canonical apply could not complete"})


@router.get("/competitions")
def list_competitions(limit: int = Query(default=50, ge=1, le=200), offset: int = Query(default=0, ge=0)) -> list[dict]:
    with SessionLocal() as session:
        rows = session.scalars(select(Competition).offset(offset).limit(limit)).all()
        return [{"id": str(row.id), "external_id": row.external_id, "name": row.name} for row in rows]


@router.get("/seasons")
def list_seasons(limit: int = Query(default=50, ge=1, le=200), offset: int = Query(default=0, ge=0)) -> list[dict]:
    with SessionLocal() as session:
        rows = session.scalars(select(Season).offset(offset).limit(limit)).all()
        return [{"id": str(row.id), "competition_id": str(row.competition_id), "external_id": row.external_id, "name": row.name} for row in rows]


@router.get("/teams")
def list_teams(limit: int = Query(default=50, ge=1, le=200), offset: int = Query(default=0, ge=0)) -> list[dict]:
    with SessionLocal() as session:
        rows = session.scalars(select(Team).offset(offset).limit(limit)).all()
        return [{"id": str(row.id), "external_id": row.external_id, "name": row.name} for row in rows]


@router.get("/fixtures")
def list_fixtures(limit: int = Query(default=50, ge=1, le=200), offset: int = Query(default=0, ge=0), season_id: str | None = None) -> list[dict]:
    with SessionLocal() as session:
        statement = select(Fixture).offset(offset).limit(limit)
        if season_id:
            statement = statement.join(Season, Fixture.season_id == Season.id).where(Season.external_id == season_id)
        rows = session.scalars(statement).all()
        return [{"id": str(row.id), "external_id": row.external_id, "season_id": str(row.season_id), "home_team_id": str(row.home_team_id), "away_team_id": str(row.away_team_id), "scheduled_at": row.scheduled_at.isoformat(), "status": row.status} for row in rows]
