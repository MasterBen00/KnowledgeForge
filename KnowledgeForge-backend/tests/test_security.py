from app.core.config import Settings
from app.core.security import constant_time_equal, new_token, token_digest


def test_token_digest_is_stable_and_not_plaintext():
    token = new_token()

    assert token_digest(token) == token_digest(token)
    assert token_digest(token) != token
    assert constant_time_equal(token_digest(token), token_digest(token))


def test_production_config_rejects_placeholder_values():
    settings = Settings(app_env="production")

    try:
        settings.validate_production()
    except RuntimeError as exc:
        message = str(exc)
    else:
        raise AssertionError("Production settings with placeholder values should fail validation")

    assert "TOKEN_SECRET" in message
    assert "RESEND_API_KEY" in message
    assert "STRIPE_SECRET_KEY" in message
    assert "SENTRY_DSN" in message


def test_production_config_accepts_complete_values():
    settings = Settings(
        app_env="production",
        token_secret="x" * 64,
        resend_api_key="re_live_real_secret",
        openai_api_key="sk_live_real_secret",
        storage_backend="s3",
        s3_bucket="knowledgeforge-production",
        s3_access_key_id="AKIAREALKEY",
        s3_secret_access_key="real-secret",
        cors_origins=["https://app.knowledgeforge.test"],
        web_base_url="https://app.knowledgeforge.test",
        public_app_domain="app.knowledgeforge.test",
        stripe_secret_key="sk_live_real",
        sentry_dsn="https://public@sentry.test/1",
    )

    settings.validate_production()
