from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AuditAction, AuditEvent


class AuditService:
    async def record(
        self,
        db: AsyncSession,
        *,
        action: AuditAction,
        organization_id: UUID | None = None,
        user_id: UUID | None = None,
        resource_type: str | None = None,
        resource_id: UUID | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
        metadata: dict | None = None,
    ) -> None:
        db.add(
            AuditEvent(
                action=action,
                organization_id=organization_id,
                user_id=user_id,
                resource_type=resource_type,
                resource_id=resource_id,
                ip_address=ip_address,
                user_agent=user_agent,
                metadata_=metadata or {},
            )
        )


audit_service = AuditService()
