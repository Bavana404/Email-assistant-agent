"""Generate reply drafts for emails using the LLM."""

from __future__ import annotations

from src.llm import llm_client
from src.logger import get_logger

logger = get_logger(__name__)

_TONE_INSTRUCTIONS = {
    "Professional": "Write in a professional, polished tone suitable for business.",
    "Friendly": "Write in a warm, approachable, and friendly tone.",
    "Formal": "Write in a formal, respectful tone appropriate for official correspondence.",
    "Casual": "Write in a relaxed, informal tone as if writing to a friend.",
}


def generate_reply(
    email: dict,
    tone: str = "Professional",
    user_instructions: str = "",
) -> str:
    """Generate a reply draft for the given email.

    Parameters
    ----------
    email:
        The parsed email dict.
    tone:
        One of Professional, Friendly, Formal, Casual.
    user_instructions:
        Optional extra instructions from the user (e.g. "Say I'll attend tomorrow").
    """
    tone_guidance = _TONE_INSTRUCTIONS.get(tone, _TONE_INSTRUCTIONS["Professional"])

    system = (
        "You are a helpful email assistant that drafts polite, well-structured replies. "
        f"{tone_guidance} "
        "Do NOT include a subject line. Start with the greeting and end with a sign-off. "
        "Keep the reply concise and to the point."
    )

    body_preview = (email.get("body") or email.get("snippet", ""))[:2000]
    prompt_parts = [
        f"Original email from: {email.get('sender', 'Unknown')}",
        f"Subject: {email.get('subject', 'No subject')}",
        f"Date: {email.get('date', '')}",
        "",
        body_preview,
        "",
    ]
    if user_instructions:
        prompt_parts.append(f"Additional instructions: {user_instructions}")
        prompt_parts.append("")

    prompt_parts.append("Draft a reply:")
    prompt = "\n".join(prompt_parts)

    draft = llm_client.simple_chat(prompt, system=system).strip()
    logger.info("Generated reply draft for email %s (tone=%s)", email.get("id", "?"), tone)
    return draft
