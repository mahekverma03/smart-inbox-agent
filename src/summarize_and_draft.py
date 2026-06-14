"""
summarize_and_draft.py
-----------------------
Uses a free-tier LLM API to:
1. Summarize long emails into 2-3 lines.
2. Draft a short reply for routine/low-priority emails.

Supports two providers (set LLM_PROVIDER in your .env file):
- "groq"   -> https://console.groq.com (free tier, very fast, Llama models)
- "gemini" -> https://aistudio.google.com (free tier, Google's models)

You only need an API key for ONE of these.
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()
LLM_API_KEY = os.getenv("LLM_API_KEY", "")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.1-8b-instant"

GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-1.5-flash:generateContent"
)


def _call_groq(prompt):
    headers = {
        "Authorization": f"Bearer {LLM_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.4,
    }
    response = requests.post(GROQ_URL, headers=headers, json=payload, timeout=30)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"].strip()


def _call_gemini(prompt):
    url = f"{GEMINI_URL}?key={LLM_API_KEY}"
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    response = requests.post(url, json=payload, timeout=30)
    response.raise_for_status()
    return response.json()["candidates"][0]["content"]["parts"][0]["text"].strip()


def _call_llm(prompt):
    if not LLM_API_KEY:
        raise ValueError("LLM_API_KEY not set. Please add it to your .env file.")

    if LLM_PROVIDER == "groq":
        return _call_groq(prompt)
    elif LLM_PROVIDER == "gemini":
        return _call_gemini(prompt)
    else:
        raise ValueError(f"Unknown LLM_PROVIDER: {LLM_PROVIDER}")


def summarize_email(subject, body):
    """Returns a 2-3 line summary of the email."""
    if not body.strip():
        return "(No body content to summarize.)"

    prompt = (
        "Summarize the following email in 2-3 short sentences. "
        "Be concise and only mention key facts and any action needed.\n\n"
        f"Subject: {subject}\n\nBody:\n{body[:2000]}"
    )
    return _call_llm(prompt)


def draft_reply(subject, body, category):
    """
    Generates a short, polite draft reply.
    Only intended for routine/low-priority categories — NOT auto-sent.
    """
    prompt = (
        "Write a short, polite, professional draft reply to the email below. "
        "Keep it under 4 sentences. Do not include a subject line, just the reply body.\n\n"
        f"Email category: {category}\n"
        f"Subject: {subject}\n\nBody:\n{body[:1500]}"
    )
    return _call_llm(prompt)


if __name__ == "__main__":
    sample_subject = "Quick question about deadline extension"
    sample_body = (
        "Hi, I wanted to ask if it would be possible to get a short "
        "extension on the assignment due to a medical issue. Thanks!"
    )

    print("Summary:")
    print(summarize_email(sample_subject, sample_body))

    print("\nDraft Reply:")
    print(draft_reply(sample_subject, sample_body, "academic / college related"))
