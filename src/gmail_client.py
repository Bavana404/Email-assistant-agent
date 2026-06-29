"""Gmail OAuth 2.0 authentication and service construction."""

from __future__ import annotations

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from src.config import GMAIL_SCOPES, CREDENTIALS_PATH, TOKEN_PATH
from src.logger import get_logger

logger = get_logger(__name__)


def authenticate_gmail() -> tuple[Credentials, object]:
    """Authenticate with Gmail and return (credentials, service).

    Uses OAuth 2.0 with local token caching.
    """
    creds: Credentials | None = None

    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), GMAIL_SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            logger.info("Refreshing expired OAuth token…")
            creds.refresh(Request())
        else:
            if not CREDENTIALS_PATH.exists():
                raise FileNotFoundError(
                    f"Missing {CREDENTIALS_PATH}. Download OAuth credentials from "
                    "Google Cloud Console and place them in the project root."
                )
            logger.info("Starting OAuth consent flow…")
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_PATH), GMAIL_SCOPES
            )
            creds = flow.run_local_server(port=0)

        TOKEN_PATH.write_text(creds.to_json())
        logger.info("Token saved to %s", TOKEN_PATH)

    service = build("gmail", "v1", credentials=creds)
    logger.info("Gmail service built successfully")
    return creds, service
