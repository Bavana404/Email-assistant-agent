# AI Email Assistant Agent

A medium-level AI Email Assistant Agent built with Python. Demonstrates how an AI agent can interact with Gmail to read emails, summarize inboxes, prioritize messages, and generate reply drafts.

The project emphasises **understanding AI agents** by implementing a clear **think → choose tool → execute → observe → respond** workflow rather than relying on heavy agent frameworks.

---

## Features

- Gmail OAuth 2.0 authentication with token caching
- Read and filter emails (unread, starred, important, last 24h, last 7d)
- Inbox summary with category breakdown
- LLM-based email classification (Work, Personal, Promotions, Finance, etc.)
- Per-email summarisation
- Reply draft generation with tone selection (Professional, Friendly, Formal, Casual)
- Save drafts to Gmail (never auto-sends)
- Full agent loop with tool-calling
- CLI interface (Rich)
- Streamlit web UI
- Structured logging

---

## Project Structure

```
email-assistant-agent/
├── app.py                  # Streamlit web interface
├── cli.py                  # CLI interface
├── requirements.txt
├── .env.example
├── credentials.json        # Google OAuth credentials (you provide)
├── token.json              # Cached OAuth token (auto-generated)
├── logs/
└── src/
    ├── __init__.py
    ├── config.py           # Centralised settings
    ├── logger.py           # Logging configuration
    ├── llm.py              # OpenAI Responses API + tool definitions
    ├── gmail_client.py     # Gmail OAuth authentication
    ├── email_reader.py     # Fetch / search emails
    ├── email_parser.py     # Parse raw Gmail messages
    ├── classifier.py       # LLM-based email classification
    ├── summarizer.py       # Inbox and per-email summarisation
    ├── reply_generator.py  # Draft reply generation
    ├── draft_manager.py    # Save drafts to Gmail
    ├── utils.py            # Shared helpers
    └── agent.py            # Core agent orchestration loop
```

---

## Prerequisites

- Python 3.11+
- A Google Cloud project with Gmail API enabled
- An OpenAI API key

---

## Google Cloud Console Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project (or select an existing one).
3. Navigate to **APIs & Services → Library**.
4. Search for **Gmail API** and enable it.
5. Go to **APIs & Services → Credentials**.
6. Click **Create Credentials → OAuth client ID**.
7. Choose **Desktop app** as the application type.
8. Download the JSON file and save it as `credentials.json` in the project root.
9. Under **OAuth consent screen**, add your Gmail address as a test user.

---

## Installation

```bash
# Clone the repository
git clone <repo-url>
cd email-assistant-agent

# Create a virtual environment
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # macOS / Linux

# Install dependencies
pip install -r requirements.txt

# Copy and fill in environment variables
copy .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `OPENAI_API_KEY` | — | Your OpenAI API key (required) |
| `MODEL_NAME` | `gpt-4o` | LLM model to use |
| `TEMPERATURE` | `0.7` | Sampling temperature |
| `MAX_EMAILS` | `20` | Max emails to fetch per request |
| `MAX_SUMMARY_LENGTH` | `200` | Max characters for summaries |
| `LOG_LEVEL` | `INFO` | Logging level |

---

## Running the CLI

```bash
python cli.py
```

Menu options:

```
1. View unread emails
2. Summarize inbox
3. Read a specific email
4. Generate reply draft
5. Save draft to Gmail
6. Search emails
7. Chat with agent
8. Exit
```

---

## Running the Streamlit App

```bash
streamlit run app.py
```

The web UI provides:

- Gmail authentication via sidebar
- Inbox list with filters
- Email preview panel
- AI summary, classification, and reply generation
- Draft editor with save-to-Gmail

---

## Architecture Overview

```
User Request
    │
    ▼
┌──────────────┐
│   Agent      │  ← agent.py (orchestration loop)
│  (think →    │
│   choose     │
│   tool →     │
│   execute →  │
│   observe)   │
└──────┬───────┘
       │
       ├─→ LLM (OpenAI)        ← llm.py
       ├─→ Gmail API            ← gmail_client.py, email_reader.py
       ├─→ Email Parser         ← email_parser.py
       ├─→ Classifier           ← classifier.py
       ├─→ Summarizer           ← summarizer.py
       ├─→ Reply Generator      ← reply_generator.py
       └─→ Draft Manager        ← draft_manager.py
```

### Agent Workflow

1. **Receive** user request
2. **Understand** intent (LLM decides which tool to call)
3. **Execute** the chosen tool (read email, summarise, classify, draft reply, save draft)
4. **Observe** the tool result
5. **Respond** with a natural-language answer or loop back for more tool calls

---

## Error Handling

The agent gracefully handles:

- Missing `credentials.json`
- Expired or invalid OAuth tokens
- Gmail API rate limits and errors
- Empty inbox / no search results
- Missing or invalid OpenAI API key
- LLM timeouts and failures

All errors are logged to `logs/email_assistant.log` and displayed in the UI.

---

## Logging

Logs are written to:

```
logs/email_assistant.log
```

Log events include:

- Authentication status
- Emails fetched
- Summaries generated
- Drafts created
- Tool calls made by the agent

---

## Extending the Agent

The modular architecture makes it easy to add new capabilities:

- **Calendar scheduling** — add a `calendar_client.py` and register new tools in `llm.py`
- **Contact management** — add a `contacts_client.py`
- **Attachment handling** — extend `email_parser.py` to download and process files
- **Multi-language support** — add language detection and translation tools

---

## License

MIT
