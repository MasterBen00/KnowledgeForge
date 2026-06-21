from uuid import UUID

from pydantic import EmailStr, Field

from app.models.enums import Role
from app.schemas.common import APIModel, Timestamped


class OrganizationCreate(APIModel):
    name: str = Field(min_length=2, max_length=160)
    slug: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9][a-z0-9-]*[a-z0-9]$")


class OrganizationRead(Timestamped):
    name: str
    slug: str
    settings: dict


class MemberRead(APIModel):
    user_id: UUID
    email: str
    role: Role


class InviteMemberRequest(APIModel):
    email: EmailStr
    role: Role = Role.member
