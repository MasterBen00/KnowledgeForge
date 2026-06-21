from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import current_user, require_org_admin
from app.core.database import get_session
from app.models import Membership, Organization, Role, User
from app.schemas import InviteMemberRequest, MemberRead, OrganizationCreate, OrganizationRead

router = APIRouter()


@router.get("", response_model=list[OrganizationRead])
async def list_organizations(user: User = Depends(current_user)) -> list[Organization]:
    return [membership.organization for membership in user.memberships]


@router.post("", response_model=OrganizationRead, status_code=status.HTTP_201_CREATED)
async def create_organization(
    payload: OrganizationCreate,
    user: User = Depends(current_user),
    db: AsyncSession = Depends(get_session),
) -> Organization:
    exists = await db.scalar(select(func.count()).select_from(Organization).where(Organization.slug == payload.slug))
    if exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Organization slug is already in use")
    organization = Organization(name=payload.name, slug=payload.slug, settings={})
    db.add(organization)
    await db.flush()
    db.add(Membership(organization_id=organization.id, user_id=user.id, role=Role.owner))
    await db.commit()
    await db.refresh(organization)
    return organization


@router.get("/{organization_id}/members", response_model=list[MemberRead])
async def list_members(
    organization_id: UUID,
    _: User = Depends(require_org_admin),
    db: AsyncSession = Depends(get_session),
) -> list[MemberRead]:
    rows = await db.scalars(
        select(Membership)
        .where(Membership.organization_id == organization_id)
        .options(selectinload(Membership.user))
    )
    return [
        MemberRead(user_id=item.user_id, email=item.user.email, role=item.role)
        for item in rows.all()
    ]


@router.post("/{organization_id}/invites", response_model=MemberRead)
async def invite_member(
    organization_id: UUID,
    payload: InviteMemberRequest,
    _: User = Depends(require_org_admin),
    db: AsyncSession = Depends(get_session),
) -> MemberRead:
    user = await db.scalar(select(User).where(User.email == payload.email.lower()))
    if not user:
        user = User(email=payload.email.lower())
        db.add(user)
        await db.flush()

    membership = await db.scalar(
        select(Membership).where(
            Membership.organization_id == organization_id,
            Membership.user_id == user.id,
        )
    )
    if not membership:
        membership = Membership(organization_id=organization_id, user_id=user.id, role=payload.role)
        db.add(membership)
    else:
        membership.role = payload.role
    await db.commit()
    return MemberRead(user_id=user.id, email=user.email, role=membership.role)
