"""LLM integration using the OpenAI Responses API with tool-calling support."""

from __future__ import annotations

import json
from typing import Any

from openai import OpenAI

from src.config import MODEL_NAME, TEMPERATURE, OPENAI_API_KEY
from src.logger import get_logger

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Tool definitions the LLM can invoke
# ---------------------------------------------------------------------------

TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "read_email",
            "description": "Read a specific email by its ID and return its full content.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email_id": {
                        "type": "string",
                        "description": "The Gmail message ID",
                    }
                },
                "required": ["email_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "summarize_inbox",
            "description": "Summarize the user's inbox with counts per category.",
            "parameters": {
                "type": "object",
                "properties": {},
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "classify_email",
            "description": "Classify an email into a category.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email_id": {
                        "type": "string",
                        "description": "The Gmail message ID",
                    }
                },
                "required": ["email_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "generate_reply",
            "description": "Generate a reply draft for an email.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email_id": {
                        "type": "string",
                        "description": "The Gmail message ID",
                    },
                    "tone": {
                        "type": "string",
                        "description": "Tone of the reply: Professional, Friendly, Formal, Casual",
                        "enum": ["Professional", "Friendly", "Formal", "Casual"],
                    },
                    "instructions": {
                        "type": "string",
                        "description": "Additional user instructions for the reply",
                    },
                },
                "required": ["email_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "save_draft",
            "description": "Save a reply draft to Gmail without sending it.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email_id": {
                        "type": "string",
                        "description": "The original email ID to reply to",
                    },
                    "draft_body": {
                        "type": "string",
                        "description": "The full text of the reply draft",
                    },
                },
                "required": ["email_id", "draft_body"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_emails",
            "description": "Search emails by keyword in subject or body.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query string",
                    }
                },
                "required": ["query"],
            },
        },
    },
]


class LLMClient:
    """Wrapper around the OpenAI chat completions API."""

    def __init__(self) -> None:
        if not OPENAI_API_KEY:
            logger.warning("OPENAI_API_KEY is not set. LLM calls will fail.")
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model = MODEL_NAME

    # ------------------------------------------------------------------
    # Public helpers
    # ------------------------------------------------------------------

    def chat(
        self,
        messages: list[dict[str, str]],
        tools: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Send a chat completion request and return the raw response dict."""
        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": TEMPERATURE,
        }
        if tools:
            kwargs["tools"] = tools

        try:
            response = self.client.chat.completions.create(**kwargs)
            choice = response.choices[0]
            return {
                "role": choice.message.role,
                "content": choice.message.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in (choice.message.tool_calls or [])
                ],
            }
        except Exception as exc:
            logger.error("LLM call failed: %s", exc)
            return {"role": "assistant", "content": f"Error: {exc}", "tool_calls": []}

    def simple_chat(self, prompt: str, system: str = "You are a helpful email assistant.") -> str:
        """Convenience wrapper for a single-turn conversation."""
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ]
        result = self.chat(messages)
        return result.get("content") or ""


llm_client = LLMClient()
