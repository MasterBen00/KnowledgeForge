from datetime import timedelta
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import utc_now
from app.models import (
    BillingInterval,
    Document,
    Invoice,
    Plan,
    Subscription,
    SubscriptionStatus,
    UsageMetric,
    UsageRecord,
)

DEFAULT_LIMITS = {
    UsageMetric.documents: 100,
    UsageMetric.storage_bytes: 1_000_000_000,
    UsageMetric.embeddings: 50_000,
    UsageMetric.chat_messages: 2_000,
    UsageMetric.ai_tokens: 2_000_000,
}

DEFAULT_PLANS = [
    {
        "name": "Starter",
        "slug": "starter",
        "monthly_price_cents": 2900,
        "annual_price_cents": 29000,
        "limits": {
            "documents": 100,
            "storage_bytes": 1_000_000_000,
            "embeddings": 50_000,
            "chat_messages": 2_000,
            "ai_tokens": 2_000_000,
        },
        "features": ["Passwordless auth", "Hybrid search", "Team workspaces"],
    },
    {
        "name": "Growth",
        "slug": "growth",
        "monthly_price_cents": 9900,
        "annual_price_cents": 99000,
        "limits": {
            "documents": 2_000,
            "storage_bytes": 50_000_000_000,
            "embeddings": 2_000_000,
            "chat_messages": 50_000,
            "ai_tokens": 50_000_000,
        },
        "features": ["Advanced RAG", "S3 storage", "Admin analytics"],
    },
    {
        "name": "Enterprise",
        "slug": "enterprise",
        "monthly_price_cents": 0,
        "annual_price_cents": 0,
        "limits": {
            "documents": None,
            "storage_bytes": None,
            "embeddings": None,
            "chat_messages": None,
            "ai_tokens": None,
        },
        "features": ["Custom limits", "Security review", "Dedicated support"],
    },
]


class BillingService:
    async def ensure_default_plans(self, db: AsyncSession) -> None:
        for data in DEFAULT_PLANS:
            plan = await db.scalar(select(Plan).where(Plan.slug == data["slug"]))
            if not plan:
                db.add(Plan(**data))
        await db.flush()

    async def list_plans(self, db: AsyncSession) -> list[Plan]:
        await self.ensure_default_plans(db)
        plans = await db.scalars(select(Plan).where(Plan.deleted_at.is_(None)).order_by(Plan.monthly_price_cents))
        return list(plans.all())

    async def active_subscription(self, db: AsyncSession, organization_id: UUID) -> Subscription | None:
        return await db.scalar(
            select(Subscription)
            .where(
                Subscription.organization_id == organization_id,
                Subscription.status.in_([SubscriptionStatus.trialing, SubscriptionStatus.active]),
            )
            .order_by(Subscription.created_at.desc())
        )

    async def change_plan(
        self,
        db: AsyncSession,
        *,
        organization_id: UUID,
        plan_slug: str,
        billing_interval: BillingInterval,
    ) -> Subscription:
        await self.ensure_default_plans(db)
        plan = await db.scalar(select(Plan).where(Plan.slug == plan_slug))
        if not plan:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found")
        existing = await self.active_subscription(db, organization_id)
        now = utc_now()
        if existing:
            existing.plan_id = plan.id
            existing.billing_interval = billing_interval
            existing.status = SubscriptionStatus.active
            existing.current_period_start = existing.current_period_start or now
            existing.current_period_end = now + timedelta(days=365 if billing_interval == BillingInterval.annual else 30)
            subscription = existing
        else:
            subscription = Subscription(
                organization_id=organization_id,
                plan_id=plan.id,
                billing_interval=billing_interval,
                status=SubscriptionStatus.active,
                current_period_start=now,
                current_period_end=now + timedelta(days=365 if billing_interval == BillingInterval.annual else 30),
            )
            db.add(subscription)
        await db.flush()
        return subscription

    async def current_limits(self, db: AsyncSession, organization_id: UUID) -> dict[UsageMetric, int | None]:
        subscription = await self.active_subscription(db, organization_id)
        if not subscription:
            return DEFAULT_LIMITS
        plan = await db.get(Plan, subscription.plan_id)
        if not plan:
            return DEFAULT_LIMITS
        return {UsageMetric(key): value for key, value in (plan.limits or {}).items()}

    async def usage_for_metric(
        self, db: AsyncSession, *, organization_id: UUID, metric: UsageMetric
    ) -> int:
        if metric == UsageMetric.documents:
            return int(
                await db.scalar(
                    select(func.count()).select_from(Document).where(Document.organization_id == organization_id)
                )
                or 0
            )
        quantity = await db.scalar(
            select(func.coalesce(func.sum(UsageRecord.quantity), 0)).where(
                UsageRecord.organization_id == organization_id,
                UsageRecord.metric == metric,
            )
        )
        return int(quantity or 0)

    async def assert_within_quota(
        self,
        db: AsyncSession,
        *,
        organization_id: UUID,
        metric: UsageMetric,
        increment: int,
    ) -> None:
        limits = await self.current_limits(db, organization_id)
        limit = limits.get(metric)
        if limit is None:
            return
        used = await self.usage_for_metric(db, organization_id=organization_id, metric=metric)
        if used + increment > limit:
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail=f"{metric.value} quota exceeded",
            )

    async def record_usage(
        self,
        db: AsyncSession,
        *,
        organization_id: UUID,
        metric: UsageMetric,
        quantity: int,
        workspace_id: UUID | None = None,
        source_type: str | None = None,
        source_id: UUID | None = None,
    ) -> UsageRecord:
        record = UsageRecord(
            organization_id=organization_id,
            workspace_id=workspace_id,
            metric=metric,
            quantity=quantity,
            source_type=source_type,
            source_id=source_id,
            period_start=utc_now(),
            period_end=utc_now(),
        )
        db.add(record)
        await db.flush()
        return record

    async def invoices(self, db: AsyncSession, organization_id: UUID) -> list[Invoice]:
        rows = await db.scalars(
            select(Invoice).where(Invoice.organization_id == organization_id).order_by(Invoice.created_at.desc())
        )
        return list(rows.all())


billing_service = BillingService()
