from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_org_admin, require_org_member
from app.core.database import get_session
from app.models import User, Workspace
from app.schemas import WorkspaceCreate, WorkspaceRead

router = APIRouter()


@router.get("", response_model=list[WorkspaceRead])
async def list_workspaces(
    organization_id: UUID,
    _: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> list[Workspace]:
    result = await db.scalars(
        select(Workspace).where(Workspace.organization_id == organization_id, Workspace.deleted_at.is_(None))
    )
    return list(result.all())


@router.post("", response_model=WorkspaceRead, status_code=status.HTTP_201_CREATED)
async def create_workspace(
    organization_id: UUID,
    payload: WorkspaceCreate,
    _: User = Depends(require_org_admin),
    db: AsyncSession = Depends(get_session),
) -> Workspace:
    exists = await db.scalar(
        select(Workspace).where(Workspace.organization_id == organization_id, Workspace.slug == payload.slug)
    )
    if exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Workspace slug is already in use")
    workspace = Workspace(
        organization_id=organization_id,
        name=payload.name,
        slug=payload.slug,
        description=payload.description,
        settings={},
    )
    db.add(workspace)
    await db.commit()
    await db.refresh(workspace)
    return workspace


@router.get("/{workspace_id}", response_model=WorkspaceRead)
async def get_workspace(
    organization_id: UUID,
    workspace_id: UUID,
    _: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> Workspace:
    workspace = await db.get(Workspace, workspace_id)
    if not workspace or workspace.organization_id != organization_id or workspace.deleted_at:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")
    return workspace
