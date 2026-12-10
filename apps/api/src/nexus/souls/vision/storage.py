import os
import re
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from uuid import uuid4


STORAGE_KEY_PATTERN = re.compile(r"[0-9a-f]{32}\.[a-z0-9]{1,10}")


class StorageError(Exception):
    pass


class StorageCollisionError(StorageError):
    pass


class StorageIntegrityError(StorageError):
    pass


@dataclass(frozen=True)
class StorageReceipt:
    storage_key: str
    sha256: str
    byte_length: int


@dataclass(frozen=True)
class StorageFile:
    storage_key: str
    sha256: str
    byte_length: int


class RawImportStorage:
    def __init__(self, root: str) -> None:
        self.root = Path(root)

    def write_atomic(self, original_filename: str, content: bytes) -> StorageReceipt:
        self.root.mkdir(parents=True, exist_ok=True)
        extension = Path(original_filename).suffix.lower()
        if not re.fullmatch(r"\.[a-z0-9]{1,10}", extension):
            extension = ""
        storage_key = f"{uuid4().hex}{extension}"
        target = self.root / storage_key
        temporary = self.root / f".{uuid4().hex}.tmp"

        try:
            with temporary.open("xb") as handle:
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
            if target.exists():
                raise StorageCollisionError(storage_key)
            os.link(temporary, target)
            temporary.unlink()
            self._fsync_directory()
        except Exception:
            if temporary.exists():
                temporary.unlink()
            raise

        return self.verify(storage_key, sha256(content).hexdigest(), len(content))

    def verify(self, storage_key: str, expected_sha256: str, expected_byte_length: int) -> StorageReceipt:
        content = self.read(storage_key)
        digest = sha256(content).hexdigest()
        if digest != expected_sha256 or len(content) != expected_byte_length:
            raise StorageIntegrityError(
                f"raw import read-back mismatch for {storage_key}"
            )
        return StorageReceipt(
            storage_key=storage_key,
            sha256=digest,
            byte_length=len(content),
        )

    def read(self, storage_key: str) -> bytes:
        self._validate_key(storage_key)
        target = self.root / storage_key
        if target.parent != self.root or not target.is_file():
            raise FileNotFoundError(storage_key)
        return target.read_bytes()

    def list_files(self) -> list[StorageFile]:
        files = []
        for target in sorted(self.root.iterdir()):
            if not target.is_file() or target.name.startswith("."):
                continue
            if not STORAGE_KEY_PATTERN.fullmatch(target.name):
                continue
            content = target.read_bytes()
            files.append(
                StorageFile(
                    storage_key=target.name,
                    sha256=sha256(content).hexdigest(),
                    byte_length=len(content),
                )
            )
        return files

    def _validate_key(self, storage_key: str) -> None:
        if not STORAGE_KEY_PATTERN.fullmatch(storage_key):
            raise StorageError("invalid raw import storage key")

    def _fsync_directory(self) -> None:
        descriptor = os.open(self.root, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
