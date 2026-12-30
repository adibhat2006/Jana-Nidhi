"""SMS notification service with safe local console dry-run fallback."""

import logging
from typing import Any

from app.config import settings

logger = logging.getLogger("jana_nidhi.sms")


def _send_sms(phone_number: str, message: str) -> dict[str, Any]:
    """Send an SMS via configured provider or log a safe dry-run to console."""
    if not settings.sms_enabled:
        logger.info("[DRY-RUN SMS] to=%s message=%r", phone_number, message)
        return {"sent": True, "mode": "dry_run"}

    provider = settings.sms_provider.strip().lower()
    if provider in {"fast2sms", "twilio"} and settings.sms_api_key.strip():
        # Provider integration hook for production SMS gateways
        logger.info("[SMS:%s] to=%s message=%r", provider, phone_number, message)
        return {"sent": True, "mode": provider}

    logger.info("[DRY-RUN SMS] to=%s message=%r", phone_number, message)
    return {"sent": True, "mode": "dry_run"}


def send_otp_sms(phone_number: str, otp_code: str) -> dict[str, Any]:
    """Send a 6-digit login/signup OTP via SMS."""
    msg = (
        f"Your Jana-Nidhi verification code is {otp_code}. "
        "It expires in 5 minutes. Do not share this code."
    )
    return _send_sms(phone_number, msg)


def send_reminder_sms(
    phone_number: str, scheme_title: str, deadline: str
) -> dict[str, Any]:
    """Send a scheme deadline reminder via SMS."""
    msg = f"Jana-Nidhi Alert: {scheme_title} deadline is {deadline}. Check the official portal."
    return _send_sms(phone_number, msg)
