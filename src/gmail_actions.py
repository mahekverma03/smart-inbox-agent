"""
gmail_actions.py
----------------
Handles writing back to Gmail:
- Creating a label (if it doesn't exist) and applying it to a message
- Saving a draft reply linked to the original thread (does NOT send it)
"""

import base64
from email.mime.text import MIMEText


def get_or_create_label(service, label_name):
    """
    Returns the label ID for `label_name`, creating it if it doesn't exist.
    """
    labels = service.users().labels().list(userId="me").execute().get("labels", [])

    for label in labels:
        if label["name"] == label_name:
            return label["id"]

    new_label = (
        service.users()
        .labels()
        .create(
            userId="me",
            body={
                "name": label_name,
                "labelListVisibility": "labelShow",
                "messageListVisibility": "show",
            },
        )
        .execute()
    )
    return new_label["id"]


def apply_label(service, message_id, label_id):
    """Applies a label to a given message."""
    service.users().messages().modify(
        userId="me",
        id=message_id,
        body={"addLabelIds": [label_id]},
    ).execute()


def create_draft_reply(service, thread_id, to_address, subject, reply_text):
    """
    Creates a draft reply in the given thread. The user can review and
    send it manually from Gmail — this script never sends automatically.
    """
    message = MIMEText(reply_text)
    message["to"] = to_address
    message["subject"] = f"Re: {subject}"

    raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()

    draft_body = {
        "message": {
            "raw": raw_message,
            "threadId": thread_id,
        }
    }

    draft = (
        service.users()
        .drafts()
        .create(userId="me", body=draft_body)
        .execute()
    )
    return draft["id"]
