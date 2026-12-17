# AI Interviewer

AI Interviewer is a Streamlit application for resume-aware mock interviews. It supports a complete text interview workflow and an optional, clearly marked Beyond Presence avatar integration. Resume parsing and the interview engine run locally; Groq is used only when `GROQ_API_KEY` is configured.

## Features

- Candidate name and target-role validation
- PDF resume validation and text extraction
- Structured resume profile extraction
- Resume-aware, role-specific question generation
- Text interview with one question at a time
- Per-answer rubric evaluation and deterministic Python score calculation
- Partial-interview reports
- Optional Beyond Presence embed configuration
- Privacy, consent and provider configuration messages
- Local email/password accounts and unauthenticated demo access

## Requirements

- Python 3.11 or newer

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r ai_interviewer\requirements.txt
Copy-Item ai_interviewer\.env.example .env
```

Edit `.env` and set `GROQ_API_KEY` to enable Groq-powered profile extraction, questions and evaluation. The app will run in transparent local-demo mode if no key is configured.

## Accounts and demo mode

Create an account from the landing page using an email address and a password of at least 12 characters. Accounts are stored in `.data\accounts.sqlite3`; passwords are stored as salted PBKDF2 hashes, never as plain text. The database is local to this app installation. Set `AUTH_DATABASE_PATH` to choose another location.

“Try demo” skips account creation and opens a sample interview setup. Demo questions and answer feedback use local fallback logic; demo answers are not sent to Groq or stored in the account database. Account sign-in lasts for the active Streamlit browser session. This student-project implementation does not include email verification, password reset, or cross-device login; use a managed identity provider before deploying for real users.

Keep the `.data` folder private and backed up appropriately if you need account data to persist. Do not commit it.

## Run

From the project root:

```powershell
streamlit run app.py
```

## Streamlit deployment

- Deploy `app.py` as the main file.
- Add the repository-root `requirements.txt` to the deployment environment.
- In Streamlit Community Cloud, add `GROQ_API_KEY` and any Beyond Presence values under **Settings > Secrets**.
- The app works without provider keys; Groq features use local fallbacks and Beyond Presence remains unavailable until configured.

## Beyond Presence

Video mode is available only after provider access is verified and configuration is supplied:

- `BEYOND_PRESENCE_API_KEY`
- `BEYOND_PRESENCE_AGENT_ID`
- `BEYOND_PRESENCE_EMBED_URL`

The provider embed must be supported by Beyond Presence and allowed in Streamlit. Until then, the app reports the unavailable integration and allows switching to text mode.

## Privacy

The app uses in-memory Streamlit session state by default and does not store uploaded resumes or transcripts in a database. Configured external providers receive only the resume text/profile and interview content needed for processing. Never commit `.env` or API keys.

## Tests

```powershell
python -m pytest ai_interviewer\tests
```
