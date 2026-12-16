from __future__ import annotations

from pathlib import Path
from typing import Dict, List

from ai_interviewer.models.schemas import InterviewQuestion, QuestionPlan, ResumeProfile
from ai_interviewer.services.groq_service import GroqService
from ai_interviewer.utils.helpers import truncate_text


def _prompt_text(name: str) -> str:
    path = Path(__file__).resolve().parents[1] / "prompts" / name
    return path.read_text(encoding="utf-8")


def generate_interview_questions(
    role: str,
    profile: ResumeProfile,
    difficulty: str,
    count: int,
    groq: GroqService,
) -> List[InterviewQuestion]:
    count = max(1, min(count, 10))
    if groq.is_configured():
        plan = groq.chat_json(
            _prompt_text("question_generation.txt"),
            (
                f"Target role: {role}\nDifficulty: {difficulty}\n"
                f"Question count: {count}\nResume profile JSON:\n"
                f"{profile.model_dump_json(indent=2)}"
            ),
            QuestionPlan,
            temperature=0.55,
            max_tokens=2600,
        )
        questions = plan.questions[:count]
        if len(questions) >= count:
            return questions

    skills = profile.skills[:4]
    skill_text = ", ".join(skills) if skills else "foundational concepts"
    templates = [
        ("resume_project", f"Tell me about a project that demonstrates your experience with {skill_text}."),
        ("technical", f"What is a core technical concept you use in a {role} role, and how would you explain it?"),
        ("problem_solving", f"How would you approach and troubleshoot an unfamiliar problem in {role} work?"),
        ("behavioural", "Describe a situation where you had to learn a new skill or tool quickly."),
        ("resume", f"Which skill or project in your resume is most relevant to {role}, and why?"),
        ("role_specific", f"What responsibilities do you expect in a {role} role, and how would you prepare?"),
        ("technical", f"How would you verify that an implementation in {role} is accurate and reliable?"),
        ("behavioural", "Tell me about a time you handled feedback or resolved a disagreement."),
        ("scenario", f"What is your step-by-step approach to a common challenge in {role} work?"),
        ("career", f"What would you like to improve most before starting your first {role} position?"),
    ]
    questions = [
        InterviewQuestion(
            question_id=index,
            category=templates[index - 1][0],
            difficulty=difficulty,
            question=templates[index - 1][1],
        )
        for index in range(1, count + 1)
    ]
    return questions


def get_next_question(
    questions: List[InterviewQuestion],
    current_index: int,
) -> InterviewQuestion | None:
    if current_index >= len(questions):
        return None
    return questions[current_index]


def process_candidate_answer(
    answer_text: str,
    question: InterviewQuestion,
    history: List[Dict],
) -> Dict:
    return {
        "question_id": question.question_id,
        "question": question.question,
        "answer_text": truncate_text(answer_text, 5000),
    }
