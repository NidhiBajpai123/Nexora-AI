
from pathlib import Path
from uuid import UUID

from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.models.dataset import Dataset
from backend.app.models.enums import DatasetFormat
from backend.app.services.dataset_storage import (
    create_dataset_storage_file,
    delete_dataset_file,
)


def create_dataset(
    db: Session,
    project_id: UUID,
    name: str,
    original_filename: str,
    file_format: DatasetFormat,
    file_path: Path,
    file_size_bytes: int,
) -> Dataset:
    """Register a previously stored dataset file in the database."""

    storage_key = file_path.name

    dataset = Dataset(
        project_id=project_id,
        name=name,
        original_filename=original_filename,
        file_format=file_format,
        file_size_bytes=file_size_bytes,
        storage_key=storage_key,
    )

    try:
        db.add(dataset)
        db.commit()
        db.refresh(dataset)
    except Exception:
        db.rollback()
        delete_dataset_file(storage_key)
        raise

    return dataset


def get_project_datasets(
    db: Session,
    project_id: UUID,
) -> list[Dataset]:
    """Return datasets belonging to the specified project."""

    return (
        db.query(Dataset)
        .filter(Dataset.project_id == project_id)
        .order_by(Dataset.created_at.desc())
        .all()
    )


def get_dataset_by_id(
    db: Session,
    project_id: UUID,
    dataset_id: UUID,
) -> Dataset | None:
    """Find a dataset within the specified project."""

    return (
        db.query(Dataset)
        .filter(
            Dataset.id == dataset_id,
            Dataset.project_id == project_id,
        )
        .first()
    )