from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_org_admin, require_org_member
from app.core.database import get_session
from app.models import User
from app.schemas.billing import (
    BillingOverview,
    ChangePlanRequest,
    PlanRead,
    RecordUsageRequest,
    SubscriptionRead,
    UsageSummary,
)
from app.services.billing import billing_service

router = APIRouter()


@router.get("/plans", response_model=list[PlanRead])
async def list_plans(db: AsyncSession = Depends(get_session)):
    return await billing_service.list_plans(db)


@router.get("/organizations/{organization_id}/billing", response_model=BillingOverview)
async def billing_overview(
    organization_id: UUID,
    _: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> BillingOverview:
    plans = await billing_service.list_plans(db)
    subscription = await billing_service.active_subscription(db, organization_id)
    plan = next((item for item in plans if subscription and item.id == subscription.plan_id), None)
    limits = await billing_service.current_limits(db, organization_id)
    usage = []
    for metric, limit in limits.items():
        used = await billing_service.usage_for_metric(db, organization_id=organization_id, metric=metric)
        usage.append(
            UsageSummary(
                metric=metric,
                used=used,
                limit=limit,
                remaining=None if limit is None else max(0, limit - used),
            )
        )
    invoices = await billing_service.invoices(db, organization_id)
    return BillingOverview(
        plan=PlanRead.model_validate(plan) if plan else None,
        subscription=SubscriptionRead.model_validate(subscription) if subscription else None,
        usage=usage,
        invoices=[
            {
                "id": str(item.id),
                "status": item.status,
                "currency": item.currency,
                "amount_due": item.amount_due,
                "amount_paid": item.amount_paid,
                "created_at": item.created_at.isoformat(),
            }
            for item in invoices
        ],
    )


@router.post("/organizations/{organization_id}/billing/subscription", response_model=SubscriptionRead)
async def change_plan(
    organization_id: UUID,
    payload: ChangePlanRequest,
    _: User = Depends(require_org_admin),
    db: AsyncSession = Depends(get_session),
):
    subscription = await billing_service.change_plan(
        db,
        organization_id=organization_id,
        plan_slug=payload.plan_slug,
        billing_interval=payload.billing_interval,
    )
    await db.commit()
    await db.refresh(subscription)
    return subscription


@router.post("/organizations/{organization_id}/billing/usage")
async def record_usage(
    organization_id: UUID,
    payload: RecordUsageRequest,
    _: User = Depends(require_org_admin),
    db: AsyncSession = Depends(get_session),
) -> dict[str, str]:
    await billing_service.record_usage(
        db,
        organization_id=organization_id,
        metric=payload.metric,
        quantity=payload.quantity,
        workspace_id=payload.workspace_id,
        source_type=payload.source_type,
        source_id=payload.source_id,
    )
    await db.commit()
    return {"status": "recorded"}
