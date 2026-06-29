"""Read and filter emails from the Gmail inbox."""

from __future__ import annotations

from typing import Any

from src.config import MAX_EMAILS
from src.logger import get_logger
from src.email_parser import parse_message

logger = get_logger(__name__)


def _build_query(filters: dict[str, Any] -> str) -> str:
    """Build a Gmail search query string from filter flags."""
    parts: list[str] = []
    if filters.get("unread"):
        parts.append("is:unread")
    if filters.get("starred"):
        parts.append("is:starred")
    if filters.get("important"):
        parts.append("is:important")
    if filters.get("last_24h"):
        parts.append("newer_than:1d")
    if filters.get("last_7d"):
        parts.append("newer_than:7d")
    return " ".join(parts)


def fetch_emails(
    service: Any,
    filters: dict[str, Any] | None = None,
    max_results: int = MAX_EMAILS,
) -> list[dict[str, Any]]:
    """Fetch emails from Gmail matching the given filters.

    Returns a list of parsed email dictionaries.
    """
    filters = filters or {}
    query = _build_query(filters)
    logger.info("Fetching emails with query=%r max=%d", query, max_results)

    try:
        results = (
            service.users()
            .messages()
            .list(userId="me", q=query, maxResults=max_results)
            .execute()
        )
    except Exception as exc:
        logger.error("Gmail API list failed: %s", exc)
        return []

    messages = results.get("messages", [])
    logger.info("Fetched %d message IDs", len(messages))

    emails: list[dict[str, Any]] = []
    for msg_stub in messages:
        try:
            full_msg = (
                service.users()
                .messages()
                .get(userId="me", id=msg_stub["id"], format="full")
                .execute()
            )
            emails.append(parse_message(full_msg))
        except Exception as exc:
            logger.warning("Failed to fetch message %s: %s", msg_stub.get("id"), exc)

    return emails


def read_single_email(service: Any, email_id: str) -> dict[str, Any] | None:
    """Fetch and parse a single email by its ID."""
    try:
        full_msg = (
            service.users()
            .messages()
            .get(userId="me", id=email_id, format="full")
            .execute()
        )
        return parse_message(full_msg)
    except Exception as exc:
        logger.error("Failed to read email %s: %s", email_id, exc)
        return None


def search_emails(service: Any, query: str, max_results: int = MAX_EMAILS) -> list[dict[str, Any]]:
    """Search emails by a free-text query."""
    logger.info("Searching emails with query=%r", query)
    try:
        results = (
            service.users()
            .messages()
            .list(userId="me", q=query, maxResults=max_results)
            .execute()
        )
    except Exception as exc:
        logger.error("Gmail search failed: %s", exc)
        return []

    messages = results.get("messages", [])
    emails: list[dict[str, Any]] = []
    for msg_stub in messages:
        try:
            full_msg = (
                service.users()
                .messages()
                .get(userId="me", id=msg_stub["id"], format="full")
                .execute()
            )
            emails.append(parse_message(full_msg))
        except Exception as exc:
            logger.warning("Failed to fetch message %s: %s", msg_stub.get("id"), exc)
    return emails
