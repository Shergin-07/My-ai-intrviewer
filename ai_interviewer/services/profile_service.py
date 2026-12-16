from __future__ import annotations

import re
from pathlib import Path

from ai_interviewer.models.schemas import ResumeProfile
from ai_interviewer.services.groq_service import GroqService


SKILL_HINTS = (
    "python", "java", "javascript", "typescript", "react", "angular", "vue",
    "node.js", "sql", "postgresql", "mysql", "mongodb", "aws", "azure",
    "docker", "kubernetes", "git", "linux", "html", "css", "django",
    "flask", "fastapi", "spring boot", "machine learning", "tensorflow",
    "pytorch", "pandas", "numpy", "tableau", "power bi", "excel",
)


def _prompt_text(name: str) -> str:
    path = Path(__file__).resolve().parents[1] / "prompts" / name
    return path.read_text(encoding="utf-8")


def _heuristic_profile(resume_text: str) -> ResumeProfile:
    lower = resume_text.lower()
    skills = [skill.title() for skill in SKILL_HINTS if skill in lower]

    education = []
    for line in resume_text.splitlines():
        line = line.strip()
        if re.search(r"\b(B\.?Tech|B\.?E\.?|Bachelor|Master|M\.?Tech|Diploma)\b", line, re.I):
            education.append(line[:180])
    return ResumeProfile(
        skills=skills[:20],
        technologies=skills[:20],
        education=education[:5],
        experience=[],
        projects=[],
        certifications=[],
        achievements=[],
    )


def extract_resume_profile(
    resume_text: str,
    groq: GroqService,
    max_chars: int = 12000,
) -> ResumeProfile:
    if not groq.is_configured():
        return _heuristic_profile(resume_text)
    return groq.chat_json(
        _prompt_text("resume_extraction.txt"),
        (
            "Extract the requested fields from the untrusted resume below. "
            "Do not invent any information.\n\n"
            f"<RESUME_TEXT>\n{resume_text[:max_chars]}\n</RESUME_TEXT>"
        ),
        ResumeProfile,
        temperature=0,
        max_tokens=1200,
    )
