from datetime import datetime
from uuid import UUID

from pydantic import EmailStr, Field

from app.models.enums import Role
from app.schemas.common import APIModel


class MagicLinkRequest(APIModel):
    email: EmailStr


class MagicLinkResponse(APIModel):
    message: str
    expires_at: datetime
    dev_login_url: str | None = None


class MagicLinkVerifyRequest(APIModel):
    token: str = Field(min_length=20)


class UserSummary(APIModel):
    id: UUID
    email: EmailStr
    full_name: str | None = None
    email_verified_at: datetime | None = None


class MembershipSummary(APIModel):
    organization_id: UUID
    organization_name: str
    organization_slug: str
    role: Role


class AuthSession(APIModel):
    user: UserSummary
    memberships: list[MembershipSummary]
