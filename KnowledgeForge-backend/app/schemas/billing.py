from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.models.enums import BillingInterval, SubscriptionStatus, UsageMetric
from app.schemas.common import APIModel, Timestamped


class PlanRead(Timestamped):
    name: str
    slug: str
    monthly_price_cents: int
    annual_price_cents: int
    limits: dict
    features: list[str]


class SubscriptionRead(APIModel):
    id: UUID
    organization_id: UUID
    plan_id: UUID
    status: SubscriptionStatus
    billing_interval: BillingInterval
    current_period_start: datetime | None
    current_period_end: datetime | None


class UsageSummary(APIModel):
    metric: UsageMetric
    used: int
    limit: int | None
    remaining: int | None


class BillingOverview(APIModel):
    plan: PlanRead | None
    subscription: SubscriptionRead | None
    usage: list[UsageSummary]
    invoices: list[dict]


class ChangePlanRequest(APIModel):
    plan_slug: str
    billing_interval: BillingInterval = BillingInterval.monthly


class RecordUsageRequest(APIModel):
    metric: UsageMetric
    quantity: int = Field(gt=0)
    workspace_id: UUID | None = None
    source_type: str | None = None
    source_id: UUID | None = None
