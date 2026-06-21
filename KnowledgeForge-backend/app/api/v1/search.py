from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_org_member
from app.core.database import get_session
from app.models import Document, User
from app.schemas import SearchResponse, SearchResult
from app.services.rag import rag_service

router = APIRouter()


@router.get("/search", response_model=SearchResponse)
async def search(
    organization_id: UUID,
    q: str = Query(min_length=1, max_length=500),
    mode: str = Query(default="hybrid", pattern="^(keyword|semantic|hybrid)$"),
    workspace_id: UUID | None = None,
    document_id: UUID | None = None,
    author_id: UUID | None = None,
    file_type: str | None = None,
    created_after: datetime | None = None,
    created_before: datetime | None = None,
    _: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> SearchResponse:
    context = await rag_service.retrieve(
        db,
        organization_id=organization_id,
        workspace_id=workspace_id,
        query=q,
        document_id=document_id,
        file_type=file_type,
        mode=mode,
        limit=20,
    )
    if author_id or created_after or created_before:
        allowed = select(Document.id).where(Document.organization_id == organization_id)
        if author_id:
            allowed = allowed.where(Document.created_by_id == author_id)
        if created_after:
            allowed = allowed.where(Document.created_at >= created_after)
        if created_before:
            allowed = allowed.where(Document.created_at <= created_before)
        allowed_ids = set((await db.scalars(allowed)).all())
        context = [item for item in context if item.document_id in allowed_ids]
    results = [
        SearchResult(
            document_id=item.document_id,
            chunk_id=item.chunk_id,
            title=item.title,
            snippet=item.snippet,
            score=item.score,
            source_url=item.source_url,
        )
        for item in context
    ]
    return SearchResponse(query=q, mode=mode, results=results)
