import logging

import resend

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    async def send_magic_link(self, email: str, login_url: str) -> None:
        if not settings.resend_api_key:
            logger.info("magic_link.dev", extra={"email": email, "login_url": login_url})
            return

        resend.api_key = settings.resend_api_key
        resend.Emails.send(
            {
                "from": settings.email_from,
                "to": email,
                "subject": "Sign in to KnowledgeForge",
                "html": (
                    "<p>Your KnowledgeForge login link is ready.</p>"
                    f'<p><a href="{login_url}">Sign in securely</a></p>'
                    "<p>This link expires shortly and can only be used once.</p>"
                ),
            }
        )


email_service = EmailService()
