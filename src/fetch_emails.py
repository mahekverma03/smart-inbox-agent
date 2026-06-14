"""
fetch_emails.py
---------------
Fetches unread emails from Gmail and parses them into a simple,
easy-to-use format (dict) for the rest of the pipeline.
"""

import base64
from src.gmail_auth import get_gmail_service


def _get_header(headers, name):
    """Helper to extract a header value (e.g., 'From', 'Subject') by name."""
    for header in headers:
        if header["name"].lower() == name.lower():
            return header["value"]
    return ""


def _get_body(payload):
    """
    Recursively extracts plain text body from a Gmail message payload.
    Emails can have nested 'parts' (multipart messages), so we walk the tree.
    """
    if "parts" in payload:
        for part in payload["parts"]:
            text = _get_body(part)
            if text:
                return text
        return ""

    if payload.get("mimeType") == "text/plain":
        data = payload.get("body", {}).get("data", "")
        if data:
            decoded = base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
            return decoded

    return ""


def fetch_unread_emails(service, max_results=10):
    """
    Fetches up to `max_results` unread emails from the inbox.

    Returns a list of dicts:
    {
        "id": str,
        "thread_id": str,
        "sender": str,
        "subject": str,
        "snippet": str,
        "body": str
    }
    """
    results = (
        service.users()
        .messages()
        .list(userId="me", labelIds=["INBOX", "UNREAD"], maxResults=max_results)
        .execute()
    )

    messages = results.get("messages", [])
    emails = []

    for msg in messages:
        msg_data = (
            service.users()
            .messages()
            .get(userId="me", id=msg["id"], format="full")
            .execute()
        )

        headers = msg_data["payload"].get("headers", [])
        body_text = _get_body(msg_data["payload"])

        emails.append({
            "id": msg_data["id"],
            "thread_id": msg_data["threadId"],
            "sender": _get_header(headers, "From"),
            "subject": _get_header(headers, "Subject"),
            "snippet": msg_data.get("snippet", ""),
            "body": body_text.strip(),
        })

    return emails


if __name__ == "__main__":
    service = get_gmail_service()
    emails = fetch_unread_emails(service, max_results=5)

    for e in emails:
        print("-" * 50)
        print(f"From: {e['sender']}")
        print(f"Subject: {e['subject']}")
        print(f"Snippet: {e['snippet']}")
