"""Save reply drafts to Gmail without sending them."""

from __future__ import annotations

import base64
from email.mime.text import MIMEText
from typing import Any

from src.logger import get_logger

logger = get_logger(__name__)


def create_draft(service: Any, email: dict, draft_body: str) -> dict[str, Any] | None:
    """Create a Gmail draft that replies to *email*.

    Returns the draft resource dict on success, None on failure.
    """
    message = MIMEText(draft_body)
    message["to"] = email.get("sender", "")
    message["subject"] = f"Re: {email.get('subject', '')}"

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")
    body = {"raw": raw, "threadId": email.get("thread_id", "")}

    try:
        result = (
            service.users()
            .drafts()
            .create(userId="me", body=body)
            .execute()
        )
        logger.info("Draft created: id=%s", result.get("id"))
        return result
    except Exception as exc:
        logger.error("Failed to create draft: %s", exc)
        return None


def list_drafts(service: Any, max_results: int = 10) -> list[dict[str, Any]]:
    """Return recent drafts from Gmail."""
    try:
        results = (
            service.users()
            .drafts()
            .list(userId="me", maxResults=max_results)
            .execute()
        )
        return results.get("drafts", [])
    except Exception as exc:
        logger.error("Failed to list drafts: %s", exc)
        return []
