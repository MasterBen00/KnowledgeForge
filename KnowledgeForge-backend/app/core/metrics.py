import time
from collections.abc import Awaitable, Callable

from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest
from starlette.requests import Request
from starlette.responses import Response

REQUESTS_TOTAL = Counter(
    "knowledgeforge_http_requests_total",
    "Total HTTP requests processed by the API",
    ["method", "path", "status"],
)
REQUEST_LATENCY_SECONDS = Histogram(
    "knowledgeforge_http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
)
BACKGROUND_JOBS_PENDING = Gauge("knowledgeforge_background_jobs_pending", "Pending background jobs")


async def record_http_metrics(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    started = time.monotonic()
    path = request.scope.get("route").path if request.scope.get("route") else request.url.path
    try:
        response = await call_next(request)
    except Exception:
        REQUESTS_TOTAL.labels(request.method, path, "500").inc()
        REQUEST_LATENCY_SECONDS.labels(request.method, path).observe(time.monotonic() - started)
        raise
    REQUESTS_TOTAL.labels(request.method, path, str(response.status_code)).inc()
    REQUEST_LATENCY_SECONDS.labels(request.method, path).observe(time.monotonic() - started)
    return response


def render_metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
