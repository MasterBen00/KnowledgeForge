import time
from collections import defaultdict, deque
from uuid import uuid4

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.core.config import settings
from app.core.metrics import record_http_metrics


class RequestIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        request_id = request.headers.get("x-request-id", str(uuid4()))
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["x-request-id"] = request_id
        return response


class MetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        return await record_http_metrics(request, call_next)


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    async def dispatch(self, request: Request, call_next) -> Response:
        client = request.client.host if request.client else "unknown"
        key = f"{client}:{request.url.path}"
        now = time.monotonic()
        window = now - 60
        hits = self._hits[key]
        while hits and hits[0] < window:
            hits.popleft()
        if len(hits) >= settings.rate_limit_per_minute:
            return Response("Rate limit exceeded", status_code=429)
        hits.append(now)
        return await call_next(request)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)
        response.headers.setdefault("x-content-type-options", "nosniff")
        response.headers.setdefault("referrer-policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("x-frame-options", "DENY")
        return response


class CsrfMiddleware(BaseHTTPMiddleware):
    SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}
    SKIP_PATHS = {"/api/v1/auth/magic-link", "/api/v1/auth/verify"}

    async def dispatch(self, request: Request, call_next) -> Response:
        if (
            settings.enable_csrf_protection
            and request.method not in self.SAFE_METHODS
            and request.url.path not in self.SKIP_PATHS
            and request.cookies.get(settings.session_cookie_name)
        ):
            cookie_token = request.cookies.get(settings.csrf_cookie_name)
            header_token = request.headers.get("x-csrf-token")
            if not cookie_token or cookie_token != header_token:
                return Response("CSRF token missing or invalid", status_code=403)
        return await call_next(request)
