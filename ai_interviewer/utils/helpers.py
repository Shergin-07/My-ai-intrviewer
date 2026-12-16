from __future__ import annotations

import uuid


def generate_session_id() -> str:
    return uuid.uuid4().hex


def truncate_text(text: str, max_chars: int) -> str:
    text = " ".join(text.split())
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rsplit(" ", 1)[0] + "..."
