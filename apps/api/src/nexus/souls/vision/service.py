import csv
import io
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import PurePath
from uuid import uuid4
from pydantic import ValidationError
from sqlalchemy import select
from nexus.core.config import get_settings
from nexus.souls.vision.contracts import (
    HistoricalFixture,
    HistoricalResultsEnvelope,
    QualityReport,
    QuarantineItem,
)
from nexus.souls.vision.models import RawImport, StorageOrphan
from nexus.souls.vision.storage import RawImportStorage, StorageReceipt


@dataclass(frozen=True)
class ParsedRecord:
    record_id: str
    item_type: str
    submitted_payload: dict
    candidate_payload: dict
    validation_state: str
    quarantine: list[QuarantineItem]


@dataclass(frozen=True)
class DatasetParseResult:
    dataset: HistoricalResultsEnvelope | None
    quality: QualityReport
    quarantine: list[QuarantineItem]
    records: list[ParsedRecord]


def parse_filename(filename: str) -> str:
    clean = PurePath(filename).name
    if clean != filename or not clean or any(ord(char) < 32 for char in clean):
        raise ValueError("unsafe original filename")
    return clean


def receipt_metadata(content: bytes, filename: str, digest: str) -> tuple[str, str, str, str]:
    dataset_id = f"receipt-{digest}"
    schema_version = "unknown"
    dataset_type = "unknown"
    source_type = "unknown"
    try:
        text = content.decode("utf-8")
        if filename.lower().endswith(".json"):
            payload = json.loads(text)
            if isinstance(payload, dict):
                dataset_id = str(payload.get("dataset_id") or dataset_id)
                schema_version = str(payload.get("schema_version") or schema_version)
                dataset_type = str(payload.get("dataset_type") or dataset_type)
                source_type = str(payload.get("source_type") or source_type)
        elif filename.lower().endswith(".csv"):
            row = next(csv.DictReader(io.StringIO(text)), None)
            if row:
                dataset_id = str(row.get("dataset_id") or dataset_id)
                schema_version = str(row.get("schema_version") or schema_version)
                dataset_type = str(row.get("dataset_type") or dataset_type)
                source_type = str(row.get("source_type") or source_type)
    except (UnicodeDecodeError, json.JSONDecodeError, csv.Error):
        pass
    return dataset_id, schema_version, dataset_type, source_type


def record_storage_orphan(
    session,
    *,
    receipt: StorageReceipt,
    reason: str,
    original_filename: str | None = None,
    media_type: str | None = None,
    raw_import_id=None,
) -> StorageOrphan:
    orphan = session.scalar(
        select(StorageOrphan).where(StorageOrphan.storage_key == receipt.storage_key)
    )
    if orphan is None:
        orphan = StorageOrphan(
            id=uuid4(),
            storage_key=receipt.storage_key,
            original_filename=original_filename,
            sha256=receipt.sha256,
            byte_length=receipt.byte_length,
            media_type=media_type,
            reason=reason,
            state="pending",
            raw_import_id=raw_import_id,
        )
        session.add(orphan)
    return orphan


def reconcile_storage_orphans(session, storage: RawImportStorage) -> dict[str, int]:
    raw_imports = session.scalars(select(RawImport)).all()
    raw_by_key = {item.storage_key: item for item in raw_imports}
    storage_files = storage.list_files()
    storage_by_key = {item.storage_key: item for item in storage_files}
    discovered = 0

    for storage_key, item in storage_by_key.items():
        if storage_key in raw_by_key:
            continue
        record_storage_orphan(
            session,
            receipt=StorageReceipt(
                storage_key=storage_key,
                sha256=item.sha256,
                byte_length=item.byte_length,
            ),
            reason="missing_receipt",
        )
        discovered += 1

    for storage_key, item in raw_by_key.items():
        if storage_key in storage_by_key:
            continue
        record_storage_orphan(
            session,
            receipt=StorageReceipt(
                storage_key=storage_key,
                sha256=item.sha256,
                byte_length=item.byte_length,
            ),
            reason="missing_file",
            original_filename=item.original_filename,
            media_type=item.media_type,
            raw_import_id=item.id,
        )
        discovered += 1

    return {"discovered": discovered, "files": len(storage_files), "receipts": len(raw_imports)}


def _json_pointer(parts: tuple[object, ...]) -> str:
    return "/" + "/".join(
        str(part).replace("~", "~0").replace("/", "~1") for part in parts
    )


def _submitted_value(payload: object, parts: tuple[object, ...]) -> object:
    value = payload
    for part in parts:
        if isinstance(value, dict) and part in value:
            value = value[part]
        elif isinstance(value, list) and isinstance(part, int) and part < len(value):
            value = value[part]
        else:
            return None
    return value


def _quarantine_errors(
    errors: list[dict],
    payload: object,
    *,
    record_id: str,
    prefix: str = "",
) -> list[QuarantineItem]:
    items = []
    for error in errors:
        location = tuple(error["loc"])
        pointer = prefix + _json_pointer(location)
        items.append(
            QuarantineItem(
                record_id=record_id,
                pointer=pointer,
                submitted_value=_submitted_value(payload, location),
                validation_code=error["type"],
                message=error["msg"],
            )
        )
    return items


def _csv_int(value: object) -> object:
    if value in (None, ""):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return value


def _csv_json(value: object, default: object) -> object:
    if value in (None, ""):
        return default
    try:
        return json.loads(str(value))
    except json.JSONDecodeError:
        return value


def _csv_fixture(row: dict[str, str]) -> dict:
    actual_result = None
    if row.get("status") == "completed":
        actual_result = {
            "home_score": _csv_int(row.get("home_score")),
            "away_score": _csv_int(row.get("away_score")),
            "period_scores": _csv_json(row.get("period_scores"), None),
            "went_to_overtime": row.get("went_to_overtime", "").lower()
            in ("true", "1", "yes"),
            "completed_at": row.get("completed_at") or None,
            "verification_status": row.get("verification_status", "unverified"),
        }
    return {
        "id": row.get("fixture_id"),
        "scheduled_at": row.get("scheduled_at"),
        "home_team_id": row.get("home_team_id"),
        "away_team_id": row.get("away_team_id"),
        "status": row.get("status"),
        "actual_result": actual_result,
        "team_statistics": _csv_json(row.get("team_statistics"), None),
        "player_statistics": _csv_json(row.get("player_statistics"), None),
        "source_ids": _csv_json(row.get("source_ids"), []),
    }


def parse_dataset_with_items(content: bytes, filename: str) -> DatasetParseResult:
    settings = get_settings()
    if len(content) > settings.vision_max_upload_bytes:
        raise ValueError("uploaded file exceeds configured size limit")
    text = content.decode("utf-8")
    if filename.lower().endswith(".json"):
        payload = json.loads(text)
    elif filename.lower().endswith(".csv"):
        reader = csv.DictReader(io.StringIO(text))
        rows = list(reader)
        if len(rows) > settings.vision_max_records:
            raise ValueError("CSV exceeds configured record limit")
        fixtures = [_csv_fixture(row) for row in rows]
        now = datetime.now(timezone.utc).isoformat()
        first_row = rows[0] if rows else {}
        payload = {
            "schema_version": first_row.get("schema_version") or "1.0.0",
            "dataset_id": first_row.get("dataset_id") or "csv-import",
            "dataset_type": first_row.get("dataset_type") or "historical_results",
            "source_type": first_row.get("source_type") or "manual",
            "created_at": first_row.get("created_at") or now,
            "data_as_of": first_row.get("data_as_of") or now,
            "league_id": first_row.get("league_id") or "csv-league",
            "season_id": first_row.get("season_id") or "csv-season",
            "sources": [],
            "fixtures": fixtures,
        }
    else:
        raise ValueError("unsupported file format")

    if not isinstance(payload, dict):
        quarantine = [
            QuarantineItem(
                record_id="dataset",
                pointer="/",
                submitted_value=payload,
                validation_code="invalid_dataset",
                message="dataset must be a JSON object",
            )
        ]
        quality = QualityReport(
            received_records=0,
            valid_records=0,
            quarantined_records=1,
            completeness="invalid",
            errors=[item.message for item in quarantine],
        )
        return DatasetParseResult(None, quality, quarantine, [])

    fixture_payloads = payload.get("fixtures")
    if not isinstance(fixture_payloads, list):
        fixture_payloads = []
        quarantine = [
            QuarantineItem(
                record_id="dataset",
                pointer="/fixtures",
                submitted_value=payload.get("fixtures"),
                validation_code="invalid_type",
                message="fixtures must be a list",
            )
        ]
    else:
        quarantine = []

    metadata_payload = dict(payload)
    metadata_payload["fixtures"] = []
    try:
        metadata = HistoricalResultsEnvelope.model_validate(metadata_payload)
    except ValidationError as exc:
        metadata_quarantine = _quarantine_errors(
            exc.errors(),
            payload,
            record_id="dataset",
        )
        quarantine.extend(metadata_quarantine)
        quality = QualityReport(
            received_records=len(fixture_payloads),
            valid_records=0,
            quarantined_records=len(quarantine),
            completeness="invalid",
            errors=[item.message for item in quarantine],
        )
        return DatasetParseResult(None, quality, quarantine, [])

    valid_fixtures = []
    records = []
    seen_record_ids = set()
    for index, fixture_payload in enumerate(fixture_payloads):
        record_id = (
            fixture_payload.get("id", f"fixtures/{index}")
            if isinstance(fixture_payload, dict)
            else f"fixtures/{index}"
        )
        prefix = f"/fixtures/{index}"
        if str(record_id) in seen_record_ids:
            duplicate_quarantine = [
                QuarantineItem(
                    record_id=str(record_id),
                    pointer=f"{prefix}/id",
                    submitted_value=record_id,
                    validation_code="duplicate_record",
                    message="record identity is duplicated in the dataset",
                )
            ]
            quarantine.extend(duplicate_quarantine)
            records.append(
                ParsedRecord(
                    record_id=str(record_id),
                    item_type="fixture",
                    submitted_payload=fixture_payload
                    if isinstance(fixture_payload, dict)
                    else {"value": fixture_payload},
                    candidate_payload={},
                    validation_state="quarantined",
                    quarantine=duplicate_quarantine,
                )
            )
            continue
        seen_record_ids.add(str(record_id))
        try:
            fixture = HistoricalFixture.model_validate(fixture_payload)
        except ValidationError as exc:
            record_quarantine = _quarantine_errors(
                exc.errors(),
                fixture_payload,
                record_id=str(record_id),
                prefix=prefix,
            )
            quarantine.extend(record_quarantine)
            records.append(
                ParsedRecord(
                    record_id=str(record_id),
                    item_type="fixture",
                    submitted_payload=fixture_payload
                    if isinstance(fixture_payload, dict)
                    else {"value": fixture_payload},
                    candidate_payload={},
                    validation_state="quarantined",
                    quarantine=record_quarantine,
                )
            )
            continue
        valid_fixtures.append(fixture)
        records.append(
            ParsedRecord(
                record_id=fixture.id,
                item_type="fixture",
                submitted_payload=fixture_payload,
                candidate_payload=fixture.model_dump(mode="json"),
                validation_state="staged",
                quarantine=[],
            )
        )

    dataset = metadata.model_copy(update={"fixtures": valid_fixtures})
    valid = len(valid_fixtures)
    received = len(fixture_payloads)
    if valid == received and not quarantine:
        completeness = "complete" if valid else "empty"
    elif valid:
        completeness = "partial"
    else:
        completeness = "invalid"
    quality = QualityReport(
        received_records=received,
        valid_records=valid,
        quarantined_records=len(quarantine),
        completeness=completeness,
        errors=[item.message for item in quarantine],
    )
    return DatasetParseResult(dataset, quality, quarantine, records)


def parse_dataset(content: bytes, filename: str) -> tuple[HistoricalResultsEnvelope | None, QualityReport, list[QuarantineItem]]:
    result = parse_dataset_with_items(content, filename)
    dataset = result.dataset if not result.quarantine else None
    return dataset, result.quality, result.quarantine
