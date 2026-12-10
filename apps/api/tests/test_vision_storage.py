from uuid import UUID, uuid4

import pytest
from sqlalchemy import select

from nexus.infrastructure.db.engine import SessionLocal
from nexus.souls.vision.models import RawImport, StorageOrphan
from nexus.souls.vision.service import reconcile_storage_orphans
from nexus.souls.vision.storage import (
    RawImportStorage,
    StorageCollisionError,
    StorageIntegrityError,
)
import nexus.souls.vision.storage as storage_module


def test_storage_write_preserves_exact_bytes_and_readback(tmp_path):
    storage = RawImportStorage(str(tmp_path))
    content = b'\xef\xbb\xbf{"fixture":"bytes"}\n'

    receipt = storage.write_atomic("historical.json", content)

    assert storage.read(receipt.storage_key) == content
    assert storage.verify(receipt.storage_key, receipt.sha256, receipt.byte_length) == receipt


def test_storage_readback_rejects_tampered_file(tmp_path):
    storage = RawImportStorage(str(tmp_path))
    receipt = storage.write_atomic("historical.json", b"original")
    (tmp_path / receipt.storage_key).write_bytes(b"tampered")

    with pytest.raises(StorageIntegrityError):
        storage.verify(receipt.storage_key, receipt.sha256, receipt.byte_length)


def test_storage_collision_never_overwrites_existing_target(tmp_path, monkeypatch):
    storage = RawImportStorage(str(tmp_path))
    fixed_uuid = UUID("11111111-1111-1111-1111-111111111111")
    monkeypatch.setattr(storage_module, "uuid4", lambda: fixed_uuid)

    first = storage.write_atomic("historical.json", b"original")
    with pytest.raises(StorageCollisionError):
        storage.write_atomic("historical.json", b"replacement")

    assert storage.read(first.storage_key) == b"original"
    assert list(tmp_path.glob("*.tmp")) == []


def test_orphan_reconciliation_reports_missing_receipt_and_missing_file(tmp_path):
    storage = RawImportStorage(str(tmp_path))
    file_receipt = storage.write_atomic("orphan.json", b"orphan")
    missing_key = f"{uuid4().hex}.json"
    with SessionLocal.begin() as session:
        session.add(
            RawImport(
                dataset_id=f"missing-file-{uuid4().hex}",
                schema_version="1.0.0",
                dataset_type="historical_results",
                source_type="manual",
                original_filename="missing.json",
                storage_key=missing_key,
                sha256="0" * 64,
                byte_length=1,
                media_type="application/json",
                state="staged",
            )
        )

    with SessionLocal.begin() as session:
        result = reconcile_storage_orphans(session, storage)

    assert result["discovered"] >= 2
    assert result["files"] >= 1
    assert result["receipts"] >= 1
    with SessionLocal() as session:
        orphans = session.scalars(
            select(StorageOrphan).where(
                StorageOrphan.storage_key.in_([file_receipt.storage_key, missing_key])
            )
        ).all()
    assert {orphan.reason for orphan in orphans} == {"missing_receipt", "missing_file"}
