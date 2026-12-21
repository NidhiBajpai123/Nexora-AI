
from pathlib import Path
from uuid import uuid4

from backend.app.core.config import settings


def create_dataset_storage_file(extension: str) -> tuple[str, Path]:
    """Create a private dataset file with a random storage key."""

    if not extension or not extension.isalnum():
        raise ValueError("Invalid dataset file extension.")

    storage_dir = Path(settings.dataset_storage_dir).resolve()
    storage_dir.mkdir(parents=True, exist_ok=True)

    storage_key = f"{uuid4().hex}.{extension.lower()}"
    file_path = storage_dir / storage_key

    with file_path.open("xb"):
        pass

    return storage_key, file_path


def delete_dataset_file(storage_key: str) -> None:
    """Delete a stored dataset file safely."""

    if not storage_key or Path(storage_key).name != storage_key:
        raise ValueError("Invalid dataset storage key.")

    storage_dir = Path(settings.dataset_storage_dir).resolve()
    file_path = (storage_dir / storage_key).resolve()

    if file_path.parent != storage_dir:
        raise ValueError("Invalid dataset storage key.")

    if file_path.is_file():
        file_path.unlink()