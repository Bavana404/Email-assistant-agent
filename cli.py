"""CLI interface for the Email Assistant Agent."""

from __future__ import annotations

import sys

from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich.panel import Panel

from src.gmail_client import authenticate_gmail
from src.agent import EmailAgent
from src.email_reader import fetch_emails
from src.summarizer import summarize_inbox, summarize_email
from src.reply_generator import generate_reply
from src.draft_manager import create_draft
from src.utils import format_email_header, truncate
from src.logger import get_logger

logger = get_logger(__name__)
console = Console()


def print_menu() -> None:
    console.print(
        Panel(
            "[bold cyan]Email Assistant Agent[/bold cyan]\n\n"
            "1. View unread emails\n"
            "2. Summarize inbox\n"
            "3. Read a specific email\n"
            "4. Generate reply draft\n"
            "5. Save draft to Gmail\n"
            "6. Search emails\n"
            "7. Chat with agent\n"
            "8. Exit",
        )
    )


def main() -> None:
    console.print("[bold green]Authenticating with Gmail…[/bold green]")
    try:
        _, service = authenticate_gmail()
    except FileNotFoundError as exc:
        console.print(f"[bold red]{exc}[/bold red]")
        sys.exit(1)

    agent = EmailAgent(service)
    console.print("[bold green]Authenticated successfully![/bold green]\n")

    selected_email_id: str | None = None
    last_draft: str | None = None

    while True:
        print_menu()
        choice = Prompt.ask("Choose an option", choices=[str(i) for i in range(1, 9)])

        if choice == "1":
            emails = fetch_emails(service, filters={"unread": True})
            if not emails:
                console.print("[yellow]No unread emails.[/yellow]")
                continue
            table = Table(title="Unread Emails")
            table.add_column("#", style="dim")
            table.add_column("From")
            table.add_column("Subject")
            table.add_column("Date")
            for i, e in enumerate(emails, 1):
                table.add_row(str(i), e["sender"], truncate(e["subject"], 50), e["date"][:16])
            console.print(table)

        elif choice == "2":
            emails = fetch_emails(service)
            summary = summarize_inbox(emails)
            console.print(Panel(summary, title="Inbox Summary"))

        elif choice == "3":
            eid = Prompt.ask("Enter email ID")
            email = agent.get_email(eid)
            if not email:
                console.print("[red]Email not found.[/red]")
                continue
            selected_email_id = eid
            console.print(Panel(
                f"[bold]From:[/bold] {email['sender']}\n"
                f"[bold]Subject:[/bold] {email['subject']}\n"
                f"[bold]Date:[/bold] {email['date']}\n\n"
                f"{email['body'][:2000]}",
                title="Email Content",
            ))
            summary = summarize_email(email)
            console.print(Panel(summary, title="AI Summary"))

        elif choice == "4":
            if not selected_email_id:
                selected_email_id = Prompt.ask("Enter email ID to reply to")
            email = agent.get_email(selected_email_id)
            if not email:
                console.print("[red]Email not found.[/red]")
                continue
            tone = Prompt.ask("Tone", choices=["Professional", "Friendly", "Formal", "Casual"], default="Professional")
            instructions = Prompt.ask("Any extra instructions (or leave blank)", default="")
            last_draft = generate_reply(email, tone=tone, user_instructions=instructions)
            console.print(Panel(last_draft, title="Draft Reply"))

        elif choice == "5":
            if not last_draft:
                console.print("[yellow]Generate a reply first (option 4).[/yellow]")
                continue
            if not selected_email_id:
                selected_email_id = Prompt.ask("Enter the original email ID")
            if Confirm.ask("Save this draft to Gmail?"):
                email = agent.get_email(selected_email_id)
                result = create_draft(service, email, last_draft)
                if result:
                    console.print(f"[green]Draft saved! ID: {result.get('id')}[/green]")
                else:
                    console.print("[red]Failed to save draft.[/red]")

        elif choice == "6":
            query = Prompt.ask("Search query")
            emails = fetch_emails(service, filters={})
            results = [e for e in emails if query.lower() in (e.get("subject", "") + e.get("body", "")).lower()]
            if not results:
                console.print("[yellow]No results.[/yellow]")
                continue
            for e in results[:10]:
                console.print(f"  [{e['id']}] {e['subject']} — {e['sender']}")

        elif choice == "7":
            user_msg = Prompt.ask("You")
            response = agent.run(user_msg)
            console.print(Panel(response, title="Agent"))

        elif choice == "8":
            console.print("[bold]Goodbye![/bold]")
            break


if __name__ == "__main__":
    main()
