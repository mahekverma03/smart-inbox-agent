"""
pipeline.py
-----------
The main automation pipeline. Run this script (manually or via a scheduler)
to process unread emails end-to-end:

  1. Fetch unread emails
  2. Classify each one
  3. Summarize the body
  4. Draft a reply (for low-priority/routine categories only)
  5. Apply a Gmail label
  6. Log results to data/processed_log.csv for the dashboard

Run with: python -m src.pipeline
"""

import os
import csv
from datetime import datetime
from dotenv import load_dotenv

from src.gmail_auth import get_gmail_service
from src.fetch_emails import fetch_unread_emails
from src.classify import classify_email
from src.summarize_and_draft import summarize_email, draft_reply
from src.gmail_actions import get_or_create_label, apply_label, create_draft_reply

load_dotenv()

MAX_EMAILS = int(os.getenv("MAX_EMAILS", 10))
PROCESSED_LABEL = os.getenv("PROCESSED_LABEL", "AI-Triaged")

# Categories for which we auto-generate a draft reply.
# Customize this based on what feels safe to auto-draft for.
DRAFT_CATEGORIES = ["academic / college related", "personal"]

LOG_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "processed_log.csv")


def log_result(row):
    """Appends a processed email's results to the CSV log for the dashboard."""
    file_exists = os.path.exists(LOG_PATH)
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

    with open(LOG_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=row.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


def run_pipeline():
    print("Authenticating with Gmail...")
    service = get_gmail_service()

    print("Fetching unread emails...")
    emails = fetch_unread_emails(service, max_results=MAX_EMAILS)
    print(f"Found {len(emails)} unread email(s).")

    if not emails:
        print("Nothing to process. Exiting.")
        return

    label_id = get_or_create_label(service, PROCESSED_LABEL)

    for email in emails:
        print(f"\nProcessing: {email['subject']}")

        # 1. Classify
        classification = classify_email(email["subject"], email["body"])
        category = classification["label"]
        print(f"  Category: {category} (confidence: {classification['confidence']})")

        # 2. Summarize
        summary = summarize_email(email["subject"], email["body"])
        print(f"  Summary: {summary}")

        # 3. Draft a reply (only for selected categories)
        draft_created = False
        if category in DRAFT_CATEGORIES:
            try:
                reply_text = draft_reply(email["subject"], email["body"], category)
                create_draft_reply(
                    service,
                    thread_id=email["thread_id"],
                    to_address=email["sender"],
                    subject=email["subject"],
                    reply_text=reply_text,
                )
                draft_created = True
                print("  Draft reply created.")
            except Exception as e:
                print(f"  Could not create draft reply: {e}")

        # 4. Apply label
        apply_label(service, email["id"], label_id)

        # 5. Log to CSV for the dashboard
        log_result({
            "timestamp": datetime.now().isoformat(),
            "subject": email["subject"],
            "sender": email["sender"],
            "category": category,
            "confidence": classification["confidence"],
            "summary": summary,
            "draft_created": draft_created,
        })

    print("\nDone! All processed emails have been logged and labeled.")


if __name__ == "__main__":
    run_pipeline()
