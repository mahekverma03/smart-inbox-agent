# Smart Inbox Triage & Auto-Response Agent

An AI-powered automation pipeline that reads your unread Gmail emails, classifies them, summarizes long ones, drafts replies for routine messages, organizes everything with labels — and visualizes it all on a dashboard. Runs automatically on a schedule.

## Why this project

Most "AI email" projects stop at a spam classifier trained on a Kaggle dataset. This project instead builds a **complete automation pipeline**: real API integration, zero-shot NLP classification (no labeled data needed), LLM-based summarization/drafting, scheduled automation, and a visual dashboard with measurable impact (estimated time saved).

## Architecture

```
                ┌─────────────────┐
                │   Gmail API      │
                │ (OAuth2, fetch   │
                │  unread emails)  │
                └────────┬─────────┘
                         │
                         ▼
                ┌─────────────────┐
                │  Classification  │
                │ (Zero-shot NLP,  │
                │  HuggingFace)    │
                └────────┬─────────┘
                         │
                         ▼
                ┌─────────────────┐
                │  LLM Layer       │
                │ - Summarize      │
                │ - Draft reply    │
                │ (Groq / Gemini)  │
                └────────┬─────────┘
                         │
                         ▼
                ┌─────────────────┐
                │  Gmail Actions   │
                │ - Apply labels   │
                │ - Save drafts    │
                └────────┬─────────┘
                         │
                         ▼
                ┌─────────────────┐
                │  CSV Log +       │
                │  Streamlit       │
                │  Dashboard       │
                └─────────────────┘
```

## Tech Stack

- **Python** — core pipeline
- **Gmail API** (OAuth2) — fetch emails, apply labels, create drafts
- **HuggingFace Transformers** (`facebook/bart-large-mnli`) — zero-shot email classification
- **Groq / Gemini API** (free tier) — summarization and reply drafting
- **Streamlit** — results dashboard
- **cron / Task Scheduler** — automated scheduling

## Project Structure

```
smart-inbox-agent/
├── credentials/              # OAuth credentials (gitignored)
├── data/
│   └── processed_log.csv     # Auto-generated log of processed emails
├── dashboard/
│   └── app.py                # Streamlit dashboard
├── src/
│   ├── gmail_auth.py          # Gmail OAuth setup
│   ├── fetch_emails.py        # Fetch & parse unread emails
│   ├── classify.py             # Zero-shot email classification
│   ├── summarize_and_draft.py  # LLM summarization + reply drafting
│   ├── gmail_actions.py        # Apply labels, create drafts
│   └── pipeline.py              # Main pipeline (ties it all together)
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

### 1. Clone and install dependencies

```bash
git clone <your-repo-url>
cd smart-inbox-agent
python -m venv venv
source venv/bin/activate    # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Set up Gmail API access

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable the **Gmail API**
4. Go to **Credentials** → **Create Credentials** → **OAuth client ID** → Application type: **Desktop app**
5. Download the JSON and save it as `credentials/credentials.json`

### 3. Get a free LLM API key

Pick one:
- **Groq** (recommended, very fast & free): https://console.groq.com/
- **Gemini**: https://aistudio.google.com/

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and add your `LLM_API_KEY` and set `LLM_PROVIDER` (`groq` or `gemini`).

### 5. First-time Gmail authentication

```bash
python -m src.gmail_auth
```

This opens a browser window to authorize access. A `token.json` file is saved for future runs.

### 6. Run the pipeline

```bash
python -m src.pipeline
```

### 7. View the dashboard

```bash
streamlit run dashboard/app.py
```

## Automating it (scheduling)

**Linux/Mac (cron):** run `crontab -e` and add:
```
0 */4 * * * cd /path/to/smart-inbox-agent && /path/to/venv/bin/python -m src.pipeline
```
This runs the pipeline every 4 hours.

**Windows:** use Task Scheduler to run `python -m src.pipeline` on a recurring trigger, with the working directory set to the project folder.

## Customization Ideas

- Change `CATEGORIES` in `src/classify.py` to match your own inbox patterns
- Adjust `DRAFT_CATEGORIES` in `src/pipeline.py` to control which emails get auto-drafted replies
- Add Slack/Telegram notifications for "urgent" category emails
- Extend the dashboard with time-series charts (emails per day, category trends)

## Safety Notes

- This project only **drafts** replies — it never sends emails automatically.
- OAuth scopes are limited to read + modify (labels/drafts); no permission to delete or send.
- Never commit `credentials.json`, `token.json`, or `.env` — these are gitignored by default.

## Resume Bullet

> Built an AI-driven email triage system using the Gmail API, HuggingFace zero-shot classification, and LLM-based summarization/draft generation, automated via cron and visualized through a Streamlit dashboard.
