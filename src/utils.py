"""Shared utility helpers."""

from __future__ import annotations

from datetime import datetime, timedelta


def is_recent(date_str: str, hours: int = 24) -> bool:
    """Return True if *date_str* is within the last *hours* hours."""
    try:
        dt = datetime.strptime(date_str[:25], "%a, %d %b %Y %H:%M:%S")
        return dt >= datetime.now() - timedelta(hours=hours)
    except (ValueError, IndexError):
        return False


def truncate(text: str, max_len: int = 100) -> str:
    """Truncate *text* with an ellipsis if it exceeds *max_len*."""
    if len(text) <= max_len:
        return text
    return text[: max_len - 1] + "…"


def format_email_header(email: dict) -> str:
    """Return a one-line summary string for display."""
    sender = email.get("sender", "Unknown")
    subject = email.get("subject", "No subject")
    date = email.get("date", "")[:16]
    flags = ""
    if email.get("is_unread"):
        flags += "📩 "
    if email.get("is_starred"):
        flags += "⭐ "
    return f"{flags}{date}  {sender}  —  {subject}"
