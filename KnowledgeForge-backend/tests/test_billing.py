from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.models import UsageMetric
from app.services.billing import billing_service


class FakeDb:
    pass


@pytest.mark.asyncio
async def test_quota_rejects_when_usage_exceeds_limit(monkeypatch):
    organization_id = uuid4()

    async def current_limits(*args, **kwargs):
      return {UsageMetric.documents: 1}

    async def usage_for_metric(*args, **kwargs):
      return 1

    monkeypatch.setattr(billing_service, "current_limits", current_limits)
    monkeypatch.setattr(billing_service, "usage_for_metric", usage_for_metric)

    with pytest.raises(HTTPException) as exc:
        await billing_service.assert_within_quota(
            FakeDb(), organization_id=organization_id, metric=UsageMetric.documents, increment=1
        )

    assert exc.value.status_code == 402
