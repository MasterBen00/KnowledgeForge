from fastapi import APIRouter, Cookie, Depends, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import current_user
from app.core.config import settings
from app.core.database import get_session
from app.schemas import AuthSession, MagicLinkRequest, MagicLinkResponse, MagicLinkVerifyRequest
from app.schemas.auth import MembershipSummary, UserSummary
from app.services.auth import auth_service

router = APIRouter()


@router.post("/magic-link", response_model=MagicLinkResponse)
async def request_magic_link(
    payload: MagicLinkRequest, request: Request, db: AsyncSession = Depends(get_session)
) -> MagicLinkResponse:
    dev_login_url, record = await auth_service.request_magic_link(
        db, email=str(payload.email), request=request
    )
    return MagicLinkResponse(
        message="Check your email for a secure sign-in link.",
        expires_at=record.expires_at,
        dev_login_url=dev_login_url,
    )


@router.post("/verify", response_model=AuthSession)
async def verify_magic_link(
    payload: MagicLinkVerifyRequest,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_session),
) -> AuthSession:
    user = await auth_service.verify_magic_link(
        db, token=payload.token, request=request, response=response
    )
    return AuthSession(
        user=UserSummary.model_validate(user),
        memberships=[
            MembershipSummary(
                organization_id=item.organization_id,
                organization_name=item.organization.name,
                organization_slug=item.organization.slug,
                role=item.role,
            )
            for item in user.memberships
        ],
    )


@router.get("/me", response_model=AuthSession)
async def me(user=Depends(current_user)) -> AuthSession:
    return AuthSession(
        user=UserSummary.model_validate(user),
        memberships=[
            MembershipSummary(
                organization_id=item.organization_id,
                organization_name=item.organization.name,
                organization_slug=item.organization.slug,
                role=item.role,
            )
            for item in user.memberships
        ],
    )


@router.post("/logout")
async def logout(
    response: Response,
    db: AsyncSession = Depends(get_session),
    session_token: str | None = Cookie(default=None, alias=settings.session_cookie_name),
) -> dict[str, str]:
    await auth_service.logout(db, token=session_token, response=response)
    response.delete_cookie(settings.session_cookie_name)
    return {"message": "Logged out"}
