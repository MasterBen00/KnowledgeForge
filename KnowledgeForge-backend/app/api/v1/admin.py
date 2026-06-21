from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import current_user
from app.core.database import get_session
from app.models import AuditEvent, Document, DocumentChunk, Embedding, Organization, User, Workspace
from app.schemas import SystemStats
from app.services.storage import storage_service

router = APIRouter()


@router.get("/stats", response_model=SystemStats)
async def stats(
    _: User = Depends(current_user),
    db: AsyncSession = Depends(get_session),
) -> SystemStats:
    async def count(model) -> int:
        return int(await db.scalar(select(func.count()).select_from(model)) or 0)

    activity = await db.scalars(select(AuditEvent).order_by(AuditEvent.created_at.desc()).limit(10))
    return SystemStats(
        organizations=await count(Organization),
        users=await count(User),
        workspaces=await count(Workspace),
        documents=await count(Document),
        embeddings=await count(Embedding),
        storage_bytes=storage_service.usage_bytes(),
        recent_activity=[
            {
                "id": str(item.id),
                "action": item.action,
                "resource_type": item.resource_type,
                "created_at": item.created_at.isoformat(),
            }
            for item in activity.all()
        ]
        + [{"metric": "chunks", "value": await count(DocumentChunk)}],
    )
