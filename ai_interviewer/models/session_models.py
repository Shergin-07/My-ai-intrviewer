from __future__ import annotations

from typing import Any, Dict, List

from pydantic import BaseModel, ConfigDict, Field

from .schemas import InterviewQuestion, ResumeProfile


class InterviewSession(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    session_id: str
    candidate_name: str
    target_role: str
    resume_profile: ResumeProfile
    interview_mode: str = "text"
    difficulty: str = "beginner"
    questions: List[InterviewQuestion] = Field(default_factory=list)
    answers: List[Dict[str, Any]] = Field(default_factory=list)
    current_question_index: int = 0
    final_score: int | None = None
