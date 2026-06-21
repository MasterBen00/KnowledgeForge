from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_org_admin, require_org_member
from app.core.database import get_session
from app.models import User
from app.schemas.settings import (
    OrganizationSettingsUpdate,
    ProviderConfigurationRead,
    ProviderConfigurationUpsert,
)
from app.services.settings import settings_service

router = APIRouter()


@router.get(
    "/organizations/{organization_id}/settings/providers",
    response_model=list[ProviderConfigurationRead],
)
async def list_provider_configs(
    organization_id: UUID,
    workspace_id: UUID | None = None,
    _: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
):
    return await settings_service.list_provider_configs(
        db, organization_id=organization_id, workspace_id=workspace_id
    )


@router.put(
    "/organizations/{organization_id}/settings/providers",
    response_model=ProviderConfigurationRead,
)
async def upsert_provider_config(
    organization_id: UUID,
    payload: ProviderConfigurationUpsert,
    _: User = Depends(require_org_admin),
    db: AsyncSession = Depends(get_session),
):
    config = await settings_service.upsert_provider_config(
        db, organization_id=organization_id, payload=payload
    )
    await db.commit()
    await db.refresh(config)
    return config


@router.patch("/organizations/{organization_id}/settings")
async def update_organization_settings(
    organization_id: UUID,
    payload: OrganizationSettingsUpdate,
    _: User = Depends(require_org_admin),
    db: AsyncSession = Depends(get_session),
) -> dict:
    org = await settings_service.update_org_settings(
        db, organization_id=organization_id, settings=payload.settings
    )
    await db.commit()
    return org.settings
