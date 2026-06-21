import os

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_INTEGRATION_TESTS") != "1",
    reason="Set RUN_INTEGRATION_TESTS=1 with PostgreSQL and Redis to run API integration tests.",
)


@pytest.mark.asyncio
async def test_health_and_openapi():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        health = await client.get("/api/v1/health")
        openapi = await client.get("/api/v1/openapi.json")

    assert health.status_code == 200
    assert openapi.status_code == 200
