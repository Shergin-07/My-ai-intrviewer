from __future__ import annotations

from pathlib import Path
import re

from ai_interviewer.models.schemas import AnswerEvaluation, DimensionScores, InterviewQuestion
from ai_interviewer.services.groq_service import GroqService


def _prompt_text(name: str) -> str:
    path = Path(__file__).resolve().parents[1] / "prompts" / name
    return path.read_text(encoding="utf-8")


def evaluate_answer(
    question: InterviewQuestion,
    answer_text: str,
    target_role: str,
    groq: GroqService,
) -> AnswerEvaluation:
    if groq.is_configured():
        return groq.chat_json(
            _prompt_text("answer_evaluation.txt"),
            (
                f"Target role: {target_role}\n"
                f"Question category: {question.category}\n"
                f"Question: {question.question}\n"
                f"Candidate answer:\n{answer_text}"
            ),
            AnswerEvaluation,
            temperature=0,
            max_tokens=1400,
        )

    words = re.findall(r"[A-Za-z0-9]+", answer_text)
    length = len(words)
    relevance = 55 if length >= 15 else 35
    role_knowledge = 65 if length >= 30 else 45
    clarity = 75 if length >= 20 else 50
    examples = 75 if re.search(r"\b(example|project|team|worked|implemented|used)\b", answer_text, re.I) else 40
    score = round(
        relevance * 0.30
        + role_knowledge * 0.30
        + clarity * 0.20
        + examples * 0.20
    )
    improvements = (
        ["Add a concise example or measurable result."]
        if examples < 60
        else ["Clarify the reasoning behind your conclusion."]
    )
    return AnswerEvaluation(
        score=score,
        dimension_scores=DimensionScores(
            relevance=relevance,
            role_knowledge=role_knowledge,
            clarity=clarity,
            examples=examples,
        ),
        strengths=["Your answer directly engaged with the interview question."]
        if length >= 15
        else ["You made an attempt to respond."],
        improvements=improvements,
        model_answer_outline="Address the question directly, explain your reasoning, and support it with a relevant project or example.",
        feedback="This is heuristic demo feedback because no Groq API key is configured.",
        rationale="The score is a transparent local estimate based on answer length and evidence cues.",
    )
