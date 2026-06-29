"""Core agent loop — think → choose tool → execute → observe → respond."""

from __future__ import annotations

import json
from typing import Any

from src.llm import llm_client, TOOLS
from src.email_reader import fetch_emails, read_single_email, search_emails
from src.summarizer import summarize_inbox, summarize_email
from src.classifier import classify_email
from src.reply_generator import generate_reply
from src.draft_manager import create_draft
from src.logger import get_logger

logger = get_logger(__name__)


class EmailAgent:
    """Orchestrates the email-assistant workflow.

    The agent maintains a conversation history and delegates to the appropriate
    tool whenever the LLM issues a tool call.
    """

    def __init__(self, gmail_service: Any) -> None:
        self.service = gmail_service
        self.email_cache: dict[str, dict] = {}
        self.conversation: list[dict[str, str]] = [
            {
                "role": "system",
                "content": (
                    "You are an AI email assistant. You help users manage their Gmail inbox. "
                    "You can read emails, summarise the inbox, classify emails, generate reply "
                    "drafts, and save drafts to Gmail. You NEVER send emails directly — you "
                    "only create drafts. Always confirm with the user before saving a draft."
                ),
            }
        ]
        # Pre-load emails so tools can reference them
        self._refresh_cache()

    # ------------------------------------------------------------------
    # Cache helpers
    # ------------------------------------------------------------------

    def _refresh_cache(self) -> None:
        """Populate the local email cache."""
        emails = fetch_emails(self.service)
        for e in emails:
            self.email_cache[e["id"]] = e

    def get_email(self, email_id: str) -> dict | None:
        """Return a cached email or fetch it on demand."""
        if email_id in self.email_cache:
            return self.email_cache[email_id]
        email = read_single_email(self.service, email_id)
        if email:
            self.email_cache[email_id] = email
        return email

    # ------------------------------------------------------------------
    # Tool dispatch
    # ------------------------------------------------------------------

    def _execute_tool(self, name: str, arguments: dict) -> str:
        """Execute a single tool and return a string result for the LLM."""
        if name == "read_email":
            email = self.get_email(arguments["email_id"])
            if not email:
                return "Email not found."
            return json.dumps(
                {
                    "sender": email["sender"],
                    "subject": email["subject"],
                    "date": email["date"],
                    "body": email["body"][:3000],
                },
                indent=2,
            )

        if name == "summarize_inbox":
            return summarize_inbox(list(self.email_cache.values()))

        if name == "classify_email":
            email = self.get_email(arguments["email_id"])
            if not email:
                return "Email not found."
            return classify_email(email)

        if name == "generate_reply":
            email = self.get_email(arguments["email_id"])
            if not email:
                return "Email not found."
            tone = arguments.get("tone", "Professional")
            instructions = arguments.get("instructions", "")
            return generate_reply(email, tone=tone, user_instructions=instructions)

        if name == "save_draft":
            email = self.get_email(arguments["email_id"])
            if not email:
                return "Email not found."
            result = create_draft(self.service, email, arguments["draft_body"])
            if result:
                return f"Draft saved successfully. Draft ID: {result.get('id')}"
            return "Failed to save draft."

        if name == "search_emails":
            results = search_emails(self.service, arguments["query"])
            if not results:
                return "No emails found matching the query."
            lines = [f"- [{e['id']}] {e['subject']} from {e['sender']}" for e in results[:10]]
            return "\n".join(lines)

        return f"Unknown tool: {name}"

    # ------------------------------------------------------------------
    # Main entry point
    # ------------------------------------------------------------------

    def run(self, user_message: str) -> str:
        """Process a user message through the agent loop.

        1. Append user message to conversation.
        2. Call the LLM (with tools).
        3. If the LLM issues tool calls, execute them and loop.
        4. Return the final assistant text.
        """
        self.conversation.append({"role": "user", "content": user_message})

        max_iterations = 6  # safety limit on tool-call loops
        for _ in range(max_iterations):
            response = llm_client.chat(self.conversation, tools=TOOLS)
            self.conversation.append(response)

            tool_calls = response.get("tool_calls", [])
            if not tool_calls:
                # No more tool calls — return final text
                return response.get("content") or ""

            # Execute each tool and feed results back
            for tc in tool_calls:
                fn_name = tc["function"]["name"]
                try:
                    fn_args = json.loads(tc["function"]["arguments"])
                except json.JSONDecodeError:
                    fn_args = {}

                logger.info("Agent calling tool: %s(%s)", fn_name, fn_args)
                result_text = self._execute_tool(fn_name, fn_args)
                self.conversation.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": result_text,
                    }
                )

        return "Agent reached the maximum number of tool iterations. Please try again."
