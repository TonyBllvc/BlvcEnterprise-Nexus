import base64
import json
import logging
from datetime import datetime
from uuid import UUID, uuid4
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from nexus.core.config import get_settings
from nexus.infrastructure.db.engine import SessionLocal
from nexus.souls.vision.auth import require_vision_apply_operator
from nexus.souls.vision.apply import (
    ApplyConflict,
    ApplyFailed,
    ApplyNotFound,
    ApplyRecoveryRequired,
    ApplyValidationError,
    apply_dataset,
)
from nexus.souls.vision.contracts import QualityReport, QuarantineItem
from nexus.souls.vision.models import (
    ApplyOperation,
    Competition,
    Fixture,
    ImportItem,
    RawImport,
    ReconciliationDecision,
    Season,
    StorageOrphan,
    Team,
)
from nexus.souls.vision.service import (
    ParsedRecord,
    parse_dataset_with_items,
    parse_filename,
    receipt_metadata,
    record_storage_orphan,
    reconcile_storage_orphans,
)
from nexus.souls.vision.reconciliation import (
    approve_reconciliation,
    reject_reconciliation,
)
from nexus.souls.vision.storage import RawImportStorage, StorageError, StorageReceipt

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


class ImportItemResponse(BaseModel):
    id: str
    item_type: str
    record_identity: str
    validation_state: str
    checkpoint: str
    candidate_payload: dict | None
    quarantine: list[dict]
    error_code: str | None
    error_message: str | None


class ReconciliationDecisionResponse(BaseModel):
    id: str
    entity_type: str
    submitted_identity: str
    source_id: str | None
    context: dict
    candidates: list[dict]
    decision_state: str
    canonical_entity_type: str | None
    canonical_entity_id: str | None
    actor: str | None
    decided_at: datetime | None


class ApplyOperationResponse(BaseModel):
    operation_key: str
    state: str
    result: dict | None
    error_code: str | None
    recovery: dict
    attempt_count: int
    started_at: datetime | None
    completed_at: datetime | None


class StorageOrphanResponse(BaseModel):
    id: str
    storage_key: str
    original_filename: str | None
    sha256: str
    byte_length: int
    media_type: str | None
    reason: str
    state: str


class ApproveDecisionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    canonical_entity_id: str
    confirmation: Literal["APPROVE_RECONCILIATION"]


class RejectDecisionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    confirmation: Literal["REJECT_RECONCILIATION"]


class DuplicateDatasetError(Exception):
    pass


def _receipt_failure_quality(message: str) -> tuple[QualityReport, list[QuarantineItem]]:
    item = QuarantineItem(
        record_id="dataset",
        pointer="/",
        submitted_value=None,
        validation_code="invalid_import",
        message=message,
    )
    return (
        QualityReport(
            received_records=0,
            valid_records=0,
            quarantined_records=1,
            completeness="invalid",
            errors=[message],
        ),
        [item],
    )


def _persist_storage_orphan(
    receipt: StorageReceipt,
    *,
    reason: str,
    filename: str,
    media_type: str,
) -> None:
    try:
        with SessionLocal.begin() as session:
            record_storage_orphan(
                session,
                receipt=receipt,
                reason=reason,
                original_filename=filename,
                media_type=media_type,
            )
    except Exception:
        logger.exception("Storage orphan could not be persisted")


def _persist_raw_import(
    *,
    receipt: StorageReceipt,
    filename: str,
    media_type: str,
    dataset_id: str,
    schema_version: str,
    dataset_type: str,
    source_type: str,
    state: str,
    quality: QualityReport,
    quarantine: list[QuarantineItem],
    records: list[ParsedRecord],
) -> UUID:
    with SessionLocal.begin() as session:
        existing = session.scalar(select(RawImport).where(RawImport.dataset_id == dataset_id))
        if existing is not None:
            raise DuplicateDatasetError(dataset_id)
        raw = RawImport(
            id=uuid4(),
            dataset_id=dataset_id,
            schema_version=schema_version,
            dataset_type=dataset_type,
            source_type=source_type,
            original_filename=filename,
            storage_key=receipt.storage_key,
            sha256=receipt.sha256,
            byte_length=receipt.byte_length,
            media_type=media_type,
            state=state,
            quality_report=quality.model_dump(),
            quarantine=[item.model_dump() for item in quarantine],
        )
        session.add(raw)
        session.flush()
        for record in records:
            session.add(
                ImportItem(
                    id=uuid4(),
                    raw_import_id=raw.id,
                    item_type=record.item_type,
                    record_identity=record.record_id,
                    schema_version=schema_version,
                    validation_state=record.validation_state,
                    submitted_payload=record.submitted_payload,
                    candidate_payload=record.candidate_payload or None,
                    quarantine=[item.model_dump() for item in record.quarantine],
                    checkpoint="staged" if record.validation_state == "staged" else "quarantined",
                )
            )
        return raw.id


@router.post("/imports", response_model=ImportReceipt)
def submit_import(request: ImportRequest) -> ImportReceipt | JSONResponse:
    try:
        filename = parse_filename(request.filename)
        content = base64.b64decode(request.content_base64, validate=True)
        settings = get_settings()
        storage = RawImportStorage(settings.vision_raw_import_dir)
        try:
            receipt = storage.write_atomic(filename, content)
        except StorageError as exc:
            logger.exception("Raw import storage failed")
            raise HTTPException(
                status_code=503,
                detail={"code": "SOURCE_UNAVAILABLE", "message": str(exc)},
            ) from exc

        dataset_id, schema_version, dataset_type, source_type = receipt_metadata(
            content,
            filename,
            receipt.sha256,
        )
        media_valid = (
            filename.lower().endswith(".json")
            and request.media_type == "application/json"
        ) or (
            filename.lower().endswith(".csv")
            and request.media_type in ("text/csv", "application/csv")
        )
        if not media_valid:
            quality, quarantine = _receipt_failure_quality("unsupported media type")
            state = "failed"
            dataset = None
            records = []
        else:
            try:
                parsed = parse_dataset_with_items(content, filename)
            except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                quality, quarantine = _receipt_failure_quality(str(exc))
                dataset = None
                records = []
            else:
                dataset = parsed.dataset
                quality = parsed.quality
                quarantine = parsed.quarantine
                records = parsed.records
            valid_count = sum(record.validation_state == "staged" for record in records)
            if valid_count and quarantine:
                state = "partially_failed"
            elif valid_count:
                state = "staged"
            else:
                state = "failed"

        if dataset is not None:
            dataset_id = dataset.dataset_id
            schema_version = dataset.schema_version
            dataset_type = dataset.dataset_type
            source_type = dataset.source_type

        try:
            import_id = _persist_raw_import(
                receipt=receipt,
                filename=filename,
                media_type=request.media_type,
                dataset_id=dataset_id,
                schema_version=schema_version,
                dataset_type=dataset_type,
                source_type=source_type,
                state=state,
                quality=quality,
                quarantine=quarantine,
                records=records,
            )
        except DuplicateDatasetError as exc:
            _persist_storage_orphan(
                receipt,
                reason="duplicate_receive",
                filename=filename,
                media_type=request.media_type,
            )
            raise HTTPException(
                status_code=409,
                detail={"code": "DATA_CONFLICT", "message": "Dataset ID already received"},
            ) from exc
        except IntegrityError as exc:
            _persist_storage_orphan(
                receipt,
                reason="database_failure",
                filename=filename,
                media_type=request.media_type,
            )
            logger.exception("Raw import persistence conflict")
            raise HTTPException(
                status_code=503,
                detail={
                    "code": "SOURCE_UNAVAILABLE",
                    "message": "Raw import could not be persisted; orphan recovery required",
                    "storage_key": receipt.storage_key,
                },
            ) from exc
        except Exception as exc:
            _persist_storage_orphan(
                receipt,
                reason="database_failure",
                filename=filename,
                media_type=request.media_type,
            )
            logger.exception("Raw import persistence failed")
            raise HTTPException(
                status_code=503,
                detail={
                    "code": "SOURCE_UNAVAILABLE",
                    "message": "Raw import could not be persisted; orphan recovery required",
                    "storage_key": receipt.storage_key,
                },
            ) from exc

        result = ImportReceipt(
            import_id=str(import_id),
            dataset_id=dataset_id,
            state=state,
            sha256=receipt.sha256,
            byte_length=receipt.byte_length,
            quality=quality,
            quarantine=quarantine,
        )
        if not media_valid:
            return JSONResponse(
                status_code=415,
                content={
                    "code": "VALIDATION_FAILED",
                    "message": "unsupported media type",
                    "receipt": result.model_dump(mode="json"),
                },
            )
        if dataset is None:
            return JSONResponse(
                status_code=422,
                content={
                    "code": "VALIDATION_FAILED",
                    "message": "Dataset failed contract validation",
                    "receipt": result.model_dump(mode="json"),
                },
            )
        return result
    except HTTPException:
        raise
    except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=422, detail={"code": "VALIDATION_FAILED", "message": str(exc)}) from exc


@router.get("/imports/{dataset_id}")
def get_import(dataset_id: str) -> dict:
    try:
        with SessionLocal() as session:
            raw = session.scalar(select(RawImport).where(RawImport.dataset_id == dataset_id))
            if raw is None:
                raise HTTPException(status_code=404, detail={"code": "VALIDATION_FAILED", "message": "Dataset not found"})
            settings = get_settings()
            storage = RawImportStorage(settings.vision_raw_import_dir)
            storage.verify(raw.storage_key, raw.sha256, raw.byte_length)
            return {"dataset_id": raw.dataset_id, "state": raw.state, "sha256": raw.sha256, "byte_length": raw.byte_length, "quality": raw.quality_report, "quarantine": raw.quarantine}
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=503, detail={"code": "SOURCE_UNAVAILABLE", "message": "Import metadata unavailable"})


@router.get("/imports/{dataset_id}/items", response_model=list[ImportItemResponse])
def get_import_items(dataset_id: str) -> list[ImportItemResponse]:
    try:
        with SessionLocal() as session:
            raw = session.scalar(select(RawImport).where(RawImport.dataset_id == dataset_id))
            if raw is None:
                raise HTTPException(status_code=404, detail={"code": "VALIDATION_FAILED", "message": "Dataset not found"})
            items = session.scalars(
                select(ImportItem).where(ImportItem.raw_import_id == raw.id)
            ).all()
            return [
                ImportItemResponse(
                    id=str(item.id),
                    item_type=item.item_type,
                    record_identity=item.record_identity,
                    validation_state=item.validation_state,
                    checkpoint=item.checkpoint,
                    candidate_payload=item.candidate_payload,
                    quarantine=item.quarantine,
                    error_code=item.error_code,
                    error_message=item.error_message,
                )
                for item in items
            ]
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=503, detail={"code": "SOURCE_UNAVAILABLE", "message": "Import items unavailable"})


@router.get("/reconciliation-decisions", response_model=list[ReconciliationDecisionResponse])
def list_reconciliation_decisions() -> list[ReconciliationDecisionResponse]:
    try:
        with SessionLocal() as session:
            decisions = session.scalars(select(ReconciliationDecision)).all()
            return [
                ReconciliationDecisionResponse(
                    id=str(decision.id),
                    entity_type=decision.entity_type,
                    submitted_identity=decision.submitted_identity,
                    source_id=decision.source_id,
                    context=decision.context,
                    candidates=decision.candidates,
                    decision_state=decision.decision_state,
                    canonical_entity_type=decision.canonical_entity_type,
                    canonical_entity_id=str(decision.canonical_entity_id)
                    if decision.canonical_entity_id
                    else None,
                    actor=decision.actor,
                    decided_at=decision.decided_at,
                )
                for decision in decisions
            ]
    except Exception:
        raise HTTPException(status_code=503, detail={"code": "SOURCE_UNAVAILABLE", "message": "Reconciliation decisions unavailable"})


@router.post("/reconciliation-decisions/{decision_id}/approve")
def approve_reconciliation_decision(
    decision_id: UUID,
    request: ApproveDecisionRequest,
    actor: str = Depends(require_vision_apply_operator),
) -> dict:
    try:
        with SessionLocal.begin() as session:
            decision = approve_reconciliation(
                session,
                decision_id=decision_id,
                canonical_entity_id=UUID(request.canonical_entity_id),
                actor=actor,
            )
            return {
                "decision_id": str(decision.id),
                "decision_state": decision.decision_state,
            }
    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail={"code": "DATA_CONFLICT", "message": str(exc)},
        ) from exc
    except Exception:
        raise HTTPException(
            status_code=503,
            detail={"code": "SOURCE_UNAVAILABLE", "message": "Decision approval failed"},
        )


@router.post("/reconciliation-decisions/{decision_id}/reject")
def reject_reconciliation_decision(
    decision_id: UUID,
    request: RejectDecisionRequest,
    actor: str = Depends(require_vision_apply_operator),
) -> dict:
    try:
        with SessionLocal.begin() as session:
            decision = reject_reconciliation(
                session,
                decision_id=decision_id,
                actor=actor,
            )
            return {
                "decision_id": str(decision.id),
                "decision_state": decision.decision_state,
            }
    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail={"code": "DATA_CONFLICT", "message": str(exc)},
        ) from exc
    except Exception:
        raise HTTPException(
            status_code=503,
            detail={"code": "SOURCE_UNAVAILABLE", "message": "Decision rejection failed"},
        )


@router.get("/operations/{operation_key}", response_model=ApplyOperationResponse)
def get_apply_operation(operation_key: str) -> ApplyOperationResponse:
    try:
        with SessionLocal() as session:
            operation = session.scalar(
                select(ApplyOperation).where(
                    ApplyOperation.operation_key == operation_key
                )
            )
            if operation is None:
                raise HTTPException(status_code=404, detail={"code": "VALIDATION_FAILED", "message": "Operation not found"})
            return ApplyOperationResponse(
                operation_key=operation.operation_key,
                state=operation.state,
                result=operation.result,
                error_code=operation.error_code,
                recovery=operation.recovery,
                attempt_count=operation.attempt_count,
                started_at=operation.started_at,
                completed_at=operation.completed_at,
            )
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=503, detail={"code": "SOURCE_UNAVAILABLE", "message": "Operation state unavailable"})


@router.get("/storage/orphans", response_model=list[StorageOrphanResponse])
def list_storage_orphans() -> list[StorageOrphanResponse]:
    try:
        with SessionLocal() as session:
            orphans = session.scalars(select(StorageOrphan)).all()
            return [
                StorageOrphanResponse(
                    id=str(orphan.id),
                    storage_key=orphan.storage_key,
                    original_filename=orphan.original_filename,
                    sha256=orphan.sha256,
                    byte_length=orphan.byte_length,
                    media_type=orphan.media_type,
                    reason=orphan.reason,
                    state=orphan.state,
                )
                for orphan in orphans
            ]
    except Exception:
        raise HTTPException(status_code=503, detail={"code": "SOURCE_UNAVAILABLE", "message": "Storage orphan report unavailable"})


@router.post("/storage/orphans/reconcile")
def reconcile_storage_orphan_report(
    actor: str = Depends(require_vision_apply_operator),
) -> dict:
    try:
        settings = get_settings()
        storage = RawImportStorage(settings.vision_raw_import_dir)
        with SessionLocal.begin() as session:
            return reconcile_storage_orphans(session, storage)
    except Exception:
        raise HTTPException(
            status_code=503,
            detail={"code": "SOURCE_UNAVAILABLE", "message": "Storage reconciliation failed"},
        )


@router.post("/apply")
def apply_import(request: ApplyRequest, actor: str = Depends(require_vision_apply_operator)) -> dict:
    try:
        operation_key = request.idempotency_key or f"dataset:{request.dataset_id}"
        settings = get_settings()
        result = apply_dataset(
            dataset_id=request.dataset_id,
            operation_key=operation_key,
            actor=actor,
            raw_import_dir=settings.vision_raw_import_dir,
        )
        return {**result, "operation_key": operation_key}
    except ApplyNotFound as exc:
        raise HTTPException(
            status_code=404,
            detail={"code": "VALIDATION_FAILED", "message": str(exc)},
        ) from exc
    except ApplyConflict as exc:
        raise HTTPException(
            status_code=409,
            detail={"code": "DATA_CONFLICT", "message": str(exc)},
        ) from exc
    except ApplyValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail={"code": "VALIDATION_FAILED", "message": str(exc)},
        ) from exc
    except ApplyRecoveryRequired as exc:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "SOURCE_UNAVAILABLE",
                "message": str(exc),
                "operation_key": request.idempotency_key or f"dataset:{request.dataset_id}",
            },
        ) from exc
    except ApplyFailed as exc:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "SOURCE_UNAVAILABLE",
                "message": "Canonical apply failed and rolled back",
                "operation_key": request.idempotency_key or f"dataset:{request.dataset_id}",
            },
        ) from exc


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
