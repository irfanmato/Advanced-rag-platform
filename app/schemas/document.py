from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class DocumentCreate(BaseModel):
    filename: str
    content_hash: str


class DocumentResponse(BaseModel):
    id: UUID
    filename: str
    content_hash: str
    total_pages: int
    file_size: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
