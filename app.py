"""Streamlit web interface for the Email Assistant Agent."""

from __future__ import annotations

import streamlit as st

from src.gmail_client import authenticate_gmail
from src.agent import EmailAgent
from src.email_reader import fetch_emails
from src.summarizer import summarize_inbox, summarize_email
from src.reply_generator import generate_reply
from src.draft_manager import create_draft
from src.classifier import classify_email
from src.utils import format_email_header
from src.config import REPLY_TONES
from src.logger import get_logger

logger = get_logger(__name__)

st.set_page_config(page_title="Email Assistant Agent", page_icon="✉️", layout="wide")


# ---------- Session state init ----------

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.service = None
    st.session_state.agent = None
    st.session_state.emails = []
    st.session_state.selected_email = None
    st.session_state.draft = ""


# ---------- Sidebar ----------

with st.sidebar:
    st.header("Settings")

    if not st.session_state.authenticated:
        if st.button("Authenticate with Gmail", use_container_width=True):
            with st.spinner("Authenticating…"):
                try:
                    _, service = authenticate_gmail()
                    st.session_state.service = service
                    st.session_state.agent = EmailAgent(service)
                    st.session_state.authenticated = True
                    st.success("Authenticated!")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Auth failed: {exc}")
    else:
        st.success("Connected to Gmail")

    st.divider()
    filter_unread = st.checkbox("Unread only", value=True)
    filter_starred = st.checkbox("Starred only", value=False)
    filter_24h = st.checkbox("Last 24 hours", value=False)

    if st.button("Refresh Inbox", use_container_width=True):
        if st.session_state.service:
            with st.spinner("Fetching emails…"):
                filters = {
                    "unread": filter_unread,
                    "starred": filter_starred,
                    "last_24h": filter_24h,
                }
                st.session_state.emails = fetch_emails(st.session_state.service, filters=filters)
                st.rerun()

# ---------- Main ----------

st.title("✉️ Email Assistant Agent")

if not st.session_state.authenticated:
    st.info("Authenticate with Gmail using the sidebar to get started.")
    st.stop()

# --- Inbox list ---
col_inbox, col_detail = st.columns([1, 2])

with col_inbox:
    st.subheader("Inbox")
    if st.session_state.emails:
        for idx, email in enumerate(st.session_state.emails):
            label = format_email_header(email)
            if st.button(label, key=f"email_{idx}", use_container_width=True):
                st.session_state.selected_email = email
    else:
        st.caption("No emails loaded. Click **Refresh Inbox** in the sidebar.")

# --- Email detail + AI tools ---
with col_detail:
    if st.session_state.selected_email:
        email = st.session_state.selected_email
        st.markdown(f"### {email.get('subject', 'No subject')}")
        st.markdown(f"**From:** {email.get('sender', 'Unknown')}  ")
        st.markdown(f"**Date:** {email.get('date', '')}")
        st.divider()
        st.text_area("Body", email.get("body", ""), height=300, disabled=True)

        # --- AI actions ---
        st.subheader("AI Tools")

        ai_col1, ai_col2 = st.columns(2)

        with ai_col1:
            if st.button("Summarize this email", use_container_width=True):
                with st.spinner("Summarizing…"):
                    summary = summarize_email(email)
                    st.info(summary)

            if st.button("Classify this email", use_container_width=True):
                with st.spinner("Classifying…"):
                    category = classify_email(email)
                    st.success(f"Category: **{category}**")

        with ai_col2:
            tone = st.selectbox("Reply tone", REPLY_TONES, index=0)
            user_instructions = st.text_input("Extra instructions (optional)")
            if st.button("Generate Reply", use_container_width=True):
                with st.spinner("Drafting reply…"):
                    draft = generate_reply(email, tone=tone, user_instructions=user_instructions)
                    st.session_state.draft = draft

        # --- Draft preview & save ---
        if st.session_state.draft:
            st.subheader("Draft Reply")
            edited_draft = st.text_area(
                "Edit draft before saving",
                st.session_state.draft,
                height=250,
                key="draft_editor",
            )
            st.session_state.draft = edited_draft

            if st.button("Save Draft to Gmail", use_container_width=True):
                with st.spinner("Saving draft…"):
                    result = create_draft(st.session_state.service, email, edited_draft)
                    if result:
                        st.success(f"Draft saved! ID: {result.get('id')}")
                    else:
                        st.error("Failed to save draft.")

    else:
        st.info("Select an email from the inbox to view details.")

# --- Inbox summary tab ---
st.divider()
with st.expander("Full Inbox Summary"):
    if st.button("Generate Inbox Summary"):
        if st.session_state.emails:
            with st.spinner("Summarizing…"):
                summary = summarize_inbox(st.session_state.emails)
                st.markdown(summary)
        else:
            st.warning("Load emails first via the sidebar.")

# --- Chat with agent ---
st.divider()
st.subheader("Chat with the Agent")
user_msg = st.text_input("Ask the agent anything about your emails")
if user_msg and st.session_state.agent:
    with st.spinner("Thinking…"):
        response = st.session_state.agent.run(user_msg)
        st.markdown(response)
