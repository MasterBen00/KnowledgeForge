from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Organization, ProviderConfiguration
from app.schemas.settings import ProviderConfigurationUpsert


class SettingsService:
    async def list_provider_configs(
        self, db: AsyncSession, *, organization_id: UUID, workspace_id: UUID | None = None
    ) -> list[ProviderConfiguration]:
        statement = select(ProviderConfiguration).where(
            ProviderConfiguration.organization_id == organization_id,
            ProviderConfiguration.deleted_at.is_(None),
        )
        if workspace_id:
            statement = statement.where(ProviderConfiguration.workspace_id == workspace_id)
        rows = await db.scalars(statement.order_by(ProviderConfiguration.is_default.desc()))
        return list(rows.all())

    async def upsert_provider_config(
        self,
        db: AsyncSession,
        *,
        organization_id: UUID,
        payload: ProviderConfigurationUpsert,
    ) -> ProviderConfiguration:
        existing = await db.scalar(
            select(ProviderConfiguration).where(
                ProviderConfiguration.organization_id == organization_id,
                ProviderConfiguration.workspace_id.is_(payload.workspace_id)
                if payload.workspace_id is None
                else ProviderConfiguration.workspace_id == payload.workspace_id,
                ProviderConfiguration.provider == payload.provider,
            )
        )
        if payload.is_default:
            await db.execute(
                update(ProviderConfiguration)
                .where(ProviderConfiguration.organization_id == organization_id)
                .values(is_default=False)
            )
        if existing:
            for key, value in payload.model_dump().items():
                setattr(existing, key, value)
            config = existing
        else:
            config = ProviderConfiguration(organization_id=organization_id, **payload.model_dump())
            db.add(config)
        await db.flush()
        return config

    async def update_org_settings(
        self, db: AsyncSession, *, organization_id: UUID, settings: dict
    ) -> Organization:
        org = await db.get(Organization, organization_id)
        org.settings = {**(org.settings or {}), **settings}
        await db.flush()
        return org


settings_service = SettingsService()
