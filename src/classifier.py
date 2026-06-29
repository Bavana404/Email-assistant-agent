"""Classify emails into categories using the LLM."""

from __future__ import annotations

from src.config import EMAIL_CATEGORIES
from src.llm import llm_client
from src.logger import get_logger

logger = get_logger(__name__)

_SYSTEM_PROMPT = (
    "You are an email classifier. Given an email's subject, sender, and snippet, "
    "classify it into exactly ONE of the following categories: "
    f"{', '.join(EMAIL_CATEGORIES)}. "
    "Reply with ONLY the category name, nothing else."
)


def classify_email(email: dict) -> str:
    """Return a single category string for the given email dict."""
    prompt = (
        f"Sender: {email.get('sender', 'Unknown')}\n"
        f"Subject: {email.get('subject', 'No subject')}\n"
        f"Snippet: {email.get('snippet', '')}\n\n"
        "Category:"
    )
    category = llm_client.simple_chat(prompt, system=_SYSTEM_PROMPT).strip()

    if category not in EMAIL_CATEGORIES:
        logger.warning("LLM returned unexpected category %r, falling back to Personal", category)
        category = "Personal"

    logger.info("Classified email %s as %s", email.get("id", "?"), category)
    return category


def classify_emails_batch(emails: list[dict]) -> dict[str, str]:
    """Classify a list of emails and return {email_id: category}."""
    results: dict[str, str] = {}
    for e in emails:
        eid = e.get("id", "")
        if eid:
            results[eid] = classify_email(e)
    return results
