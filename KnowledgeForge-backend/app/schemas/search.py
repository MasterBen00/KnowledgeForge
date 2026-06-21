from datetime import datetime
from uuid import UUID

from app.schemas.common import APIModel


class SearchFilters(APIModel):
    workspace_id: UUID | None = None
    document_id: UUID | None = None
    author_id: UUID | None = None
    file_type: str | None = None
    created_after: datetime | None = None
    created_before: datetime | None = None


class SearchResult(APIModel):
    document_id: UUID
    chunk_id: UUID | None = None
    title: str
    snippet: str
    score: float
    source_url: str | None = None


class SearchResponse(APIModel):
    query: str
    mode: str
    results: list[SearchResult]
