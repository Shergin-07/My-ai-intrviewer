from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


@dataclass(frozen=True)
class Settings:
    groq_api_key: str | None
    groq_model: str
    beyond_api_key: str | None
    beyond_agent_id: str | None
    beyond_embed_url: str | None
    max_resume_mb: int
    max_resume_chars: int
    request_timeout: int
    max_question_count: int


def _streamlit_secret(name: str, default: str | None = None) -> str | None:
    try:
        import streamlit as st

        value = st.secrets.get(name)
        if value:
            return str(value)
    except Exception:
        pass
    return default


def get_settings() -> Settings:
    groq_key = os.getenv("GROQ_API_KEY") or _streamlit_secret("GROQ_API_KEY")
    beyond_key = os.getenv("BEYOND_PRESENCE_API_KEY") or _streamlit_secret(
        "BEYOND_PRESENCE_API_KEY"
    )

    return Settings(
        groq_api_key=groq_key,
        groq_model=os.getenv("GROQ_MODEL")
        or _streamlit_secret("GROQ_MODEL", "llama-3.3-70b-versatile")
        or "llama-3.3-70b-versatile",
        beyond_api_key=beyond_key,
        beyond_agent_id=os.getenv("BEYOND_PRESENCE_AGENT_ID")
        or _streamlit_secret("BEYOND_PRESENCE_AGENT_ID"),
        beyond_embed_url=os.getenv("BEYOND_PRESENCE_EMBED_URL")
        or _streamlit_secret("BEYOND_PRESENCE_EMBED_URL"),
        max_resume_mb=int(os.getenv("MAX_RESUME_MB", "5")),
        max_resume_chars=int(os.getenv("MAX_RESUME_CHARS", "12000")),
        request_timeout=int(os.getenv("REQUEST_TIMEOUT_SECONDS", "45")),
        max_question_count=int(os.getenv("MAX_QUESTION_COUNT", "10")),
    )
