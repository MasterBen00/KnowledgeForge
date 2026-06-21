from datetime import datetime
from typing import Generic, TypeVar
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class APIModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ErrorResponse(APIModel):
    detail: str
    request_id: str | None = None


class Page(APIModel, Generic[T]):
    items: list[T]
    total: int
    limit: int = Field(ge=1, le=100)
    offset: int = Field(ge=0)


class IdResponse(APIModel):
    id: UUID


class Timestamped(APIModel):
    id: UUID
    created_at: datetime
    updated_at: datetime
