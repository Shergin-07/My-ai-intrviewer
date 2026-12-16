from ai_interviewer.models.schemas import (
    AnswerEvaluation,
    DimensionScores,
)
from ai_interviewer.services.scoring_service import (
    calculate_final_report,
    calculate_final_score,
)


def make_record(score: int) -> dict:
    return {
        "evaluation": AnswerEvaluation(
            score=score,
            dimension_scores=DimensionScores(
                relevance=score,
                role_knowledge=score,
                clarity=score,
                examples=score,
            ),
            strengths=["Clear explanation"],
            improvements=["Add a measurable result"],
        )
    }


def test_final_score_is_arithmetic_mean():
    assert calculate_final_score([make_record(80), make_record(60)]) == 70


def test_unanswered_questions_do_not_affect_score():
    assert calculate_final_score([]) == 0
    assert calculate_final_score([make_record(75)]) == 75


def test_report_calculates_python_score():
    report = calculate_final_report(
        [make_record(80), make_record(60)],
        "Python Developer",
    )
    assert report.overall_score == 70
