"""Parse raw Gmail API messages into clean dictionaries."""

from __future__ import annotations

import base64
import html
import re
from typing import Any
from datetime import datetime


def _get_header(headers: list[dict[str, str]], name: str) -> str:
    """Extract a header value by name (case-insensitive)."""
    for h in headers:
        if h.get("name", "").lower() == name.lower():
            return h.get("value", "")
    return ""


def _decode_body(part: dict[str, Any]) -> str:
    """Recursively extract the plain-text body from a MIME part."""
    mime_type = part.get("mimeType", "")
    body_data = part.get("body", {}).get("data", "")

    if mime_type == "text/plain" and body_data:
        return base64.urlsafe_b64decode(body_data).decode("utf-8", errors="replace")

    if mime_type == "text/html" and body_data and not body_data.isspace():
        raw = base64.urlsafe_b64decode(body_data).decode("utf-8", errors="replace")
        text = re.sub(r"<[^>]+>", " ", raw)
        text = html.unescape(text)
        return re.sub(r"\s+", " ", text).strip()

    for sub in part.get("parts", []):
        result = _decode_body(sub)
        if result:
            return result
    return ""


def _extract_attachments(parts: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Collect attachment metadata (filename + mime type) from MIME parts."""
    attachments: list[dict[str, str]] = []
    for p in parts:
        filename = p.get("filename", "")
        if filename:
            attachments.append(
                {"filename": filename, "mime_type": p.get("mimeType", "unknown")}
            )
        attachments.extend(_extract_attachments(p.get("parts", [])))
    return attachments


def parse_message(raw: dict[str, Any]) -> dict[str, Any]:
    """Parse a full Gmail message into a structured dict."""
    headers = raw.get("payload", {}).get("headers", [])

    date_str = _get_header(headers, "Date")
    try:
        date_obj = datetime.strptime(date_str[:25], "%a, %d %b %Y %H:%M:%S")
    except (ValueError, IndexError):
        date_obj = datetime.min

    return {
        "id": raw.get("id", ""),
        "thread_id": raw.get("threadId", ""),
        "sender": _get_header(headers, "From"),
        "to": _get_header(headers, "To"),
        "subject": _get_header(headers, "Subject"),
        "date": date_str,
        "date_obj": date_obj,
        "snippet": raw.get("snippet", ""),
        "body": _decode_body(raw.get("payload", {})),
        "labels": raw.get("labelIds", []),
        "attachments": _extract_attachments(raw.get("payload", {}).get("parts", [])),
        "is_unread": "UNREAD" in raw.get("labelIds", []),
        "is_starred": "STARRED" in raw.get("labelIds", []),
        "is_important": "IMPORTANT" in raw.get("labelIds", []),
    }
