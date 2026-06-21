from fastapi import APIRouter
from sqlalchemy import text
from starlette.responses import JSONResponse, Response

from app.core.database import engine
from app.core.metrics import BACKGROUND_JOBS_PENDING, render_metrics
from app.services.queue import get_queue

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready")
async def ready() -> Response:
    checks: dict[str, str] = {}
    status_code = 200
    try:
        async with engine.connect() as connection:
            await connection.execute(text("select 1"))
        checks["database"] = "ok"
    except Exception:
        checks["database"] = "error"
        status_code = 503
    try:
        get_queue().connection.ping()
        checks["redis"] = "ok"
    except Exception:
        checks["redis"] = "error"
        status_code = 503
    return JSONResponse({"status": "ok" if status_code == 200 else "error", "checks": checks}, status_code=status_code)


@router.get("/metrics")
async def metrics() -> Response:
    try:
        BACKGROUND_JOBS_PENDING.set(get_queue().count)
    except Exception:
        BACKGROUND_JOBS_PENDING.set(0)
    return render_metrics()
