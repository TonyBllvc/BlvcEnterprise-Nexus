import csv
import io
import json
from datetime import datetime, timezone
from pathlib import PurePath
from pydantic import ValidationError
from nexus.core.config import get_settings
from nexus.souls.vision.contracts import (
    HistoricalResultsEnvelope,
    QualityReport,
    QuarantineItem,
)


def parse_filename(filename: str) -> str:
    clean = PurePath(filename).name
    if clean != filename or not clean or any(ord(char) < 32 for char in clean):
        raise ValueError("unsafe original filename")
    return clean


def parse_dataset(content: bytes, filename: str) -> tuple[HistoricalResultsEnvelope | None, QualityReport, list[QuarantineItem]]:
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
        fixtures = []
        for row in rows:
            actual_result = None
            if row.get("status") == "completed":
                actual_result = {
                    "home_score": int(row["home_score"]),
                    "away_score": int(row["away_score"]),
                    "went_to_overtime": row.get("went_to_overtime", "").lower() in ("true", "1", "yes"),
                    "completed_at": row.get("completed_at") or None,
                    "verification_status": row.get("verification_status", "unverified"),
                }
            fixtures.append({
                "id": row["fixture_id"],
                "scheduled_at": row["scheduled_at"],
                "home_team_id": row["home_team_id"],
                "away_team_id": row["away_team_id"],
                "status": row["status"],
                "actual_result": actual_result,
                "team_statistics": None,
                "source_ids": [],
            })
        now = datetime.now(timezone.utc).isoformat()
        payload = {
            "schema_version": "1.0.0",
            "dataset_id": row.get("dataset_id", "csv-import") if rows else "csv-import",
            "dataset_type": "historical_results",
            "source_type": "manual",
            "created_at": row.get("created_at") if rows and row.get("created_at") else now,
            "data_as_of": row.get("data_as_of") if rows and row.get("data_as_of") else now,
            "league_id": row.get("league_id", "csv-league") if rows else "csv-league",
            "season_id": row.get("season_id", "csv-season") if rows else "csv-season",
            "sources": [],
            "fixtures": fixtures,
        }
    else:
        raise ValueError("unsupported file format")

    try:
        dataset = HistoricalResultsEnvelope.model_validate(payload)
    except ValidationError as exc:
        quarantine = []
        for error in exc.errors():
            pointer = "/" + "/".join(str(part) for part in error["loc"])
            quarantine.append(QuarantineItem(
                record_id=str(error["loc"][0]) if error["loc"] else "dataset",
                pointer=pointer,
                submitted_value=None,
                validation_code=error["type"],
                message=error["msg"],
            ))
        quality = QualityReport(
            received_records=len(payload.get("fixtures", [])) if isinstance(payload, dict) else 0,
            valid_records=0,
            quarantined_records=len(quarantine),
            completeness="invalid",
            errors=[item.message for item in quarantine],
        )
        return None, quality, quarantine

    if len(dataset.fixtures) > settings.vision_max_records:
        raise ValueError("dataset exceeds configured record limit")
    quarantine = []
    valid = len(dataset.fixtures)
    quality = QualityReport(
        received_records=len(dataset.fixtures),
        valid_records=valid,
        quarantined_records=len(quarantine),
        completeness="complete" if valid else "empty",
        warnings=[],
    )
    return dataset, quality, quarantine
