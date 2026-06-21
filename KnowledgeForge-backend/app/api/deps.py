from uuid import UUID

from fastapi import Cookie, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_session
from app.models import Membership, Role, User
from app.services.auth import auth_service


async def current_user(
    db: AsyncSession = Depends(get_session),
    session_token: str | None = Cookie(default=None, alias=settings.session_cookie_name),
) -> User:
    user = await auth_service.get_user_for_session(db, session_token)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    return user


def membership_for(user: User, organization_id: UUID) -> Membership | None:
    return next((item for item in user.memberships if item.organization_id == organization_id), None)


async def require_org_member(organization_id: UUID, user: User = Depends(current_user)) -> User:
    if not membership_for(user, organization_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Organization access denied")
    return user


async def require_org_admin(organization_id: UUID, user: User = Depends(current_user)) -> User:
    membership = membership_for(user, organization_id)
    if not membership or membership.role not in {Role.owner, Role.admin}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")
    return user
