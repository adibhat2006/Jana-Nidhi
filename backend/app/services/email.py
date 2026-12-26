"""Email notification service with safe local dry-run fallback."""

import logging
import smtplib
from email.message import EmailMessage

from app.config import settings

logger = logging.getLogger("jana_nidhi.email")


def send_email(
    to_email: str,
    subject: str,
    body_text: str,
    body_html: str | None = None,
) -> bool:
    """Send an email via configured SMTP (TLS port 587) or log a safe dry-run."""
    if not settings.email_enabled or not settings.smtp_host.strip():
        logger.info("[DRY-RUN EMAIL] to=%s subject=%r", to_email, subject)
        return True

    from_addr = (
        settings.smtp_from_email.strip()
        or settings.smtp_user.strip()
        or settings.smtp_from
    )
    msg = EmailMessage()
    msg["From"] = from_addr
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body_text)
    if body_html:
        msg.add_alternative(body_html, subtype="html")

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
        server.ehlo()
        if settings.smtp_port == 587 or (settings.smtp_user and settings.smtp_password):
            server.starttls()
            server.ehlo()
        if settings.smtp_user and settings.smtp_password:
            server.login(settings.smtp_user, settings.smtp_password)
        server.send_message(msg)
    return True
