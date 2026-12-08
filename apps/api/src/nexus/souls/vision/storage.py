from hashlib import sha256
from pathlib import Path
from uuid import uuid4


class RawImportStorage:
    def __init__(self, root: str) -> None:
        self.root = Path(root)

    def write_atomic(self, original_filename: str, content: bytes) -> tuple[str, str, int]:
        self.root.mkdir(parents=True, exist_ok=True)
        import_id = uuid4()
        extension = Path(original_filename).suffix.lower()
        storage_key = f"{import_id}{extension}"
        target = self.root / storage_key
        temporary = self.root / f".{import_id}.tmp"
        with temporary.open("xb") as handle:
            handle.write(content)
            handle.flush()
        temporary.replace(target)
        digest = sha256(content).hexdigest()
        return storage_key, digest, len(content)

    def read(self, storage_key: str) -> bytes:
        target = self.root / storage_key
        if target.parent != self.root or not target.is_file():
            raise FileNotFoundError(storage_key)
        return target.read_bytes()

    def delete(self, storage_key: str) -> None:
        target = self.root / storage_key
        if target.parent == self.root and target.is_file():
            target.unlink()
