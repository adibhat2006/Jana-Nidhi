"""Email notification service with safe local dry-run fallback."""

import logging
import smtplib
from email.message import EmailMessage

from app.config import settings

logger = logging.getLogger("jana_nidhi.email")


def send_email(to_email: str, subject: str, body: str) -> bool:
    """Send an email via configured SMTP or log a safe dry-run in local dev."""
    if not settings.smtp_host.strip():
        logger.info("[DRY-RUN EMAIL] to=%s subject=%r", to_email, subject)
        return True

    msg = EmailMessage()
    msg["From"] = settings.smtp_from
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
        if settings.smtp_user and settings.smtp_password:
            server.starttls()
            server.login(settings.smtp_user, settings.smtp_password)
        server.send_message(msg)
    return True
