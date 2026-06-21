import hashlib
import hmac
import secrets
from datetime import UTC, datetime

from app.core.config import settings


def utc_now() -> datetime:
    return datetime.now(UTC)


def new_token() -> str:
    return secrets.token_urlsafe(48)


def token_digest(token: str) -> str:
    keyed = hmac.new(settings.token_secret.encode(), token.encode(), hashlib.sha256)
    return keyed.hexdigest()


def constant_time_equal(left: str, right: str) -> bool:
    return hmac.compare_digest(left, right)
