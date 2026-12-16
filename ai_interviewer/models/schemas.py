from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field, field_validator


class ResumeProfile(BaseModel):
    candidate_name: str | None = None
    education: List[str] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)
    technologies: List[str] = Field(default_factory=list)
    experience: List[str] = Field(default_factory=list)
    projects: List[str] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)

    @field_validator(
        "education",
        "skills",
        "technologies",
        "experience",
        "projects",
        "certifications",
        "achievements",
        mode="before",
    )
    @classmethod
    def normalize_lists(cls, value):
        if value is None:
            return []
        if isinstance(value, str):
            return [value.strip()] if value.strip() else []
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return []


class InterviewQuestion(BaseModel):
    question_id: int = Field(ge=1)
    category: str = Field(min_length=1)
    difficulty: str = Field(min_length=1)
    question: str = Field(min_length=5)


class QuestionPlan(BaseModel):
    questions: List[InterviewQuestion] = Field(default_factory=list)


class DimensionScores(BaseModel):
    relevance: int = Field(ge=0, le=100)
    role_knowledge: int = Field(ge=0, le=100)
    clarity: int = Field(ge=0, le=100)
    examples: int = Field(ge=0, le=100)


class AnswerEvaluation(BaseModel):
    score: int = Field(ge=0, le=100)
    dimension_scores: DimensionScores
    strengths: List[str] = Field(default_factory=list)
    improvements: List[str] = Field(default_factory=list)
    model_answer_outline: str = ""
    feedback: str = ""
    rationale: str = ""

    @field_validator("strengths", "improvements", mode="before")
    @classmethod
    def normalize_feedback_lists(cls, value):
        if value is None:
            return []
        if isinstance(value, str):
            return [value.strip()] if value.strip() else []
        return value


class AnswerSubmission(BaseModel):
    question_id: int = Field(ge=1)
    answer_text: str = Field(min_length=1)


class InterviewReport(BaseModel):
    overall_score: int = Field(ge=0, le=100)
    dimension_scores: DimensionScores
    strengths: List[str] = Field(default_factory=list)
    improvement_areas: List[str] = Field(default_factory=list)
    recommended_topics: List[str] = Field(default_factory=list)
    summary: str = ""
