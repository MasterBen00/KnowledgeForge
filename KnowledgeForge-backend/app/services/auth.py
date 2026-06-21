import re
from datetime import timedelta

from fastapi import HTTPException, Request, Response, status
from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.core.security import new_token, token_digest, utc_now
from app.models import AuditAction, MagicLinkToken, Membership, Organization, Role, Session, User
from app.services.audit import audit_service
from app.services.email import email_service


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "organization"


class AuthService:
    async def request_magic_link(
        self, db: AsyncSession, *, email: str, request: Request
    ) -> tuple[str | None, MagicLinkToken]:
        token = new_token()
        expires_at = utc_now() + timedelta(minutes=settings.magic_link_ttl_minutes)
        record = MagicLinkToken(
            email=email.lower(),
            token_hash=token_digest(token),
            expires_at=expires_at,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
        db.add(record)
        await db.flush()

        login_url = f"{settings.web_base_url}/auth/verify?token={token}"
        await email_service.send_magic_link(email, login_url)
        await db.commit()

        return (login_url if settings.app_env == "local" else None), record

    async def verify_magic_link(
        self, db: AsyncSession, *, token: str, request: Request, response: Response
    ) -> User:
        now = utc_now()
        token_hash = token_digest(token)
        token_record = await db.scalar(
            select(MagicLinkToken).where(
                MagicLinkToken.token_hash == token_hash,
                MagicLinkToken.used_at.is_(None),
                MagicLinkToken.expires_at > now,
            )
        )
        if not token_record:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid login link")

        user = await db.scalar(select(User).where(User.email == token_record.email))
        if not user:
            user = User(email=token_record.email, email_verified_at=now, last_login_at=now)
            db.add(user)
            await db.flush()
            await self._bootstrap_membership(db, user)
        else:
            user.email_verified_at = user.email_verified_at or now
            user.last_login_at = now

        token_record.used_at = now
        raw_session_token = new_token()
        session = Session(
            user_id=user.id,
            token_hash=token_digest(raw_session_token),
            expires_at=now + timedelta(minutes=settings.session_ttl_minutes),
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
        db.add(session)
        await audit_service.record(
            db,
            action=AuditAction.login,
            user_id=user.id,
            ip_address=session.ip_address,
            user_agent=session.user_agent,
        )
        await db.commit()

        response.set_cookie(
            settings.session_cookie_name,
            raw_session_token,
            max_age=settings.session_ttl_minutes * 60,
            httponly=True,
            secure=settings.app_env == "production",
            samesite="lax",
        )
        csrf_token = new_token()
        response.set_cookie(
            settings.csrf_cookie_name,
            csrf_token,
            max_age=settings.session_ttl_minutes * 60,
            httponly=False,
            secure=settings.app_env == "production",
            samesite="lax",
        )
        loaded_user = await db.scalar(
            select(User)
            .where(User.id == user.id)
            .options(selectinload(User.memberships).selectinload(Membership.organization))
        )
        return loaded_user or user

    async def logout(self, db: AsyncSession, *, token: str | None, response: Response) -> None:
        if token:
            session = await db.scalar(select(Session).where(Session.token_hash == token_digest(token)))
            if session:
                session.revoked_at = utc_now()
                await audit_service.record(db, action=AuditAction.logout, user_id=session.user_id)
                await db.commit()
        response.delete_cookie(settings.session_cookie_name)
        response.delete_cookie(settings.csrf_cookie_name)

    async def get_user_for_session(self, db: AsyncSession, token: str | None) -> User | None:
        if not token:
            return None
        session = await db.scalar(
            select(Session)
            .where(
                Session.token_hash == token_digest(token),
                Session.revoked_at.is_(None),
                Session.expires_at > utc_now(),
            )
            .options(
                selectinload(Session.user)
                .selectinload(User.memberships)
                .selectinload(Membership.organization)
            )
        )
        return session.user if session else None

    async def _bootstrap_membership(self, db: AsyncSession, user: User) -> None:
        domain = user.email.split("@", 1)[-1].split(".", 1)[0]
        slug = _slugify(domain)
        organization = await db.scalar(select(Organization).where(Organization.slug == slug))
        if not organization:
            organization = Organization(name=f"{domain.title()} Team", slug=slug, settings={})
            db.add(organization)
            await db.flush()
            role = Role.owner
        else:
            role = Role.member
        db.add(Membership(organization_id=organization.id, user_id=user.id, role=role))

    def current_user_query(self) -> Select[tuple[User]]:
        return select(User).options(selectinload(User.memberships).selectinload(Membership.organization))


auth_service = AuthService()
