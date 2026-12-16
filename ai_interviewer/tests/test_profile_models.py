import pytest
from pydantic import ValidationError

from ai_interviewer.models.schemas import (
    InterviewQuestion,
    ResumeProfile,
)


def test_resume_profile_normalizes_missing_lists():
    profile = ResumeProfile.model_validate(
        {"skills": None, "projects": "Capstone project"}
    )
    assert profile.skills == []
    assert profile.projects == ["Capstone project"]


def test_interview_question_requires_valid_fields():
    question = InterviewQuestion(
        question_id=1,
        category="technical",
        difficulty="beginner",
        question="Explain Python exception handling.",
    )
    assert question.question_id == 1

    with pytest.raises(ValidationError):
        InterviewQuestion(
            question_id=0,
            category="",
            difficulty="",
            question="",
        )
