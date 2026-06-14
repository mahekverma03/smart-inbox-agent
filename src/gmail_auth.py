"""
gmail_auth.py
-------------
Handles Gmail API authentication using OAuth2.

SETUP INSTRUCTIONS:
1. Go to https://console.cloud.google.com/
2. Create a new project (or use an existing one).
3. Enable the "Gmail API" under APIs & Services > Library.
4. Go to APIs & Services > Credentials > Create Credentials > OAuth client ID.
   - Application type: Desktop app
5. Download the JSON file and save it as: credentials/credentials.json
6. Run this script once (python src/gmail_auth.py) — it will open a browser
   window for you to log in and authorize access. A token.json file will be
   created automatically in credentials/ for future runs.
"""

import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Scopes determine what the app can do:
# - gmail.readonly  -> read emails
# - gmail.modify    -> add labels, create drafts (does NOT allow sending automatically)
SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.modify",
]

CREDENTIALS_DIR = os.path.join(os.path.dirname(__file__), "..", "credentials")
TOKEN_PATH = os.path.join(CREDENTIALS_DIR, "token.json")
CREDS_PATH = os.path.join(CREDENTIALS_DIR, "credentials.json")


def get_gmail_service():
    """
    Returns an authenticated Gmail API service object.
    Handles token refresh and first-time login automatically.
    """
    creds = None

    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDS_PATH):
                raise FileNotFoundError(
                    f"Missing {CREDS_PATH}. Follow the setup instructions "
                    "at the top of gmail_auth.py to download credentials.json."
                )
            flow = InstalledAppFlow.from_client_secrets_file(CREDS_PATH, SCOPES)
            creds = flow.run_local_server(port=0)

        # Save the credentials for the next run
        with open(TOKEN_PATH, "w") as token_file:
            token_file.write(creds.to_json())

    service = build("gmail", "v1", credentials=creds)
    return service


if __name__ == "__main__":
    # Quick test: authenticate and print the user's email address
    service = get_gmail_service()
    profile = service.users().getProfile(userId="me").execute()
    print(f"Authenticated successfully as: {profile['emailAddress']}")
