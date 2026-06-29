"""Summarize emails and the overall inbox using the LLM."""

from __future__ import annotations

from src.config import MAX_SUMMARY_LENGTH
from src.llm import llm_client
from src.classifier import classify_emails_batch
from src.logger import get_logger

logger = get_logger(__name__)

_SYSTEM_PROMPT = (
    f"You are an email summarizer. Produce concise summaries of no more than "
    f"{MAX_SUMMARY_LENGTH} characters. Focus on key facts, action items, and deadlines."
)


def summarize_email(email: dict) -> str:
    """Generate a short summary for a single email."""
    body_preview = (email.get("body") or email.get("snippet", ""))[:2000]
    prompt = (
        f"From: {email.get('sender', 'Unknown')}\n"
        f"Subject: {email.get('subject', 'No subject')}\n"
        f"Date: {email.get('date', '')}\n\n"
        f"{body_preview}\n\n"
        "Summary:"
    )
    summary = llm_client.simple_chat(prompt, system=_SYSTEM_PROMPT).strip()
    logger.info("Summarized email %s", email.get("id", "?"))
    return summary


def summarize_inbox(emails: list[dict]) -> str:
    """Produce a high-level inbox summary with category counts."""
    if not emails:
        return "Your inbox is empty."

    categories = classify_emails_batch(emails)
    counts: dict[str, int] = {}
    for cat in categories.values():
        counts[cat] = counts.get(cat, 0) + 1

    total = len(emails)
    unread = sum(1 for e in emails if e.get("is_unread"))
    important = sum(1 for e in emails if e.get("is_important"))

    lines = [
        "## Inbox Summary",
        f"**Total emails fetched:** {total}",
        f"**Unread:** {unread}",
        f"**Important:** {important}",
        "",
        "### Category Breakdown",
    ]
    for cat, cnt in sorted(counts.items(), key=lambda x: -x[1]):
        lines.append(f"- **{cat}**: {cnt}")

    # Identify urgent / important items
    urgent = [e for e in emails if e.get("is_important") or e.get("is_starred")]
    if urgent:
        lines.append("")
        lines.append("### Urgent / Starred")
        for e in urgent[:5]:
            lines.append(f"- {e.get('subject', 'No subject')} — from {e.get('sender', 'Unknown')}")

    result = "\n".join(lines)
    logger.info("Generated inbox summary for %d emails", total)
    return result
