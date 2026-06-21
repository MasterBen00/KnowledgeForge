from uuid import UUID

from pydantic import Field

from app.schemas.common import APIModel, Timestamped


class WorkspaceCreate(APIModel):
    name: str = Field(min_length=2, max_length=160)
    slug: str = Field(min_length=2, max_length=100, pattern=r"^[a-z0-9][a-z0-9-]*[a-z0-9]$")
    description: str | None = Field(default=None, max_length=2000)


class WorkspaceRead(Timestamped):
    organization_id: UUID
    name: str
    slug: str
    description: str | None
    settings: dict
