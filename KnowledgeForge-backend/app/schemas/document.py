from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.models.enums import DocumentStatus, KnowledgeSourceType
from app.schemas.common import APIModel, Timestamped


class KnowledgeSourceCreate(APIModel):
    workspace_id: UUID
    source_type: KnowledgeSourceType
    name: str
    metadata: dict = Field(default_factory=dict)


class KnowledgeSourceRead(Timestamped):
    organization_id: UUID
    workspace_id: UUID
    source_type: KnowledgeSourceType
    name: str
    metadata_: dict


class DocumentRead(Timestamped):
    organization_id: UUID
    workspace_id: UUID
    title: str
    file_name: str
    file_type: str
    language: str | None
    status: DocumentStatus
    failure_reason: str | None


class DocumentVersionRead(Timestamped):
    document_id: UUID
    version_number: int
    checksum_sha256: str
    metadata_: dict
    is_restored: bool


class DocumentCompareResponse(APIModel):
    left_version_id: UUID
    right_version_id: UUID
    summary: str
    changed_chunks: list[dict]


class DocumentRestoreResponse(APIModel):
    document_id: UUID
    restored_version_id: UUID
    active_version_id: UUID
    status: DocumentStatus


class UploadAccepted(APIModel):
    document_id: UUID
    version_id: UUID
    status: DocumentStatus
    queued_at: datetime
