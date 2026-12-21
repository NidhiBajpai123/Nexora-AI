
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from backend.app.models.enums import DatasetFormat, DatasetStatus


class DatasetCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=150)


class DatasetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    project_id: UUID
    name: str
    original_filename: str
    file_format: DatasetFormat
    file_size_bytes: int
    status: DatasetStatus
    created_at: datetime
    updated_at: datetime