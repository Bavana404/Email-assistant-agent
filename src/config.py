"""Centralized configuration for the Email Assistant Agent."""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

CREDENTIALS_PATH = BASE_DIR / "credentials.json"
TOKEN_PATH = BASE_DIR / "token.json"

GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/gmail.modify",
]

MODEL_NAME: str = os.getenv("MODEL_NAME", "gpt-4o")
TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.7"))
MAX_EMAILS: int = int(os.getenv("MAX_EMAILS", "20"))
MAX_SUMMARY_LENGTH: int = int(os.getenv("MAX_SUMMARY_LENGTH", "200"))
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

EMAIL_CATEGORIES = [
    "Work",
    "Personal",
    "Promotions",
    "Finance",
    "Shopping",
    "Social",
    "Newsletters",
    "Spam",
]

REPLY_TONES = ["Professional", "Friendly", "Formal", "Casual"]
