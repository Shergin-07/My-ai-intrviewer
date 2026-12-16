from __future__ import annotations

from typing import Iterable, List

from ai_interviewer.models.schemas import DimensionScores, InterviewReport


def calculate_dimension_scores(
    answer_records: Iterable[dict],
) -> DimensionScores:
    records = [record for record in answer_records if record.get("evaluation")]
    if not records:
        return DimensionScores(relevance=0, role_knowledge=0, clarity=0, examples=0)

    def average(field: str) -> int:
        values = [record["evaluation"].dimension_scores.model_dump()[field] for record in records]
        return round(sum(values) / len(values))

    return DimensionScores(
        relevance=average("relevance"),
        role_knowledge=average("role_knowledge"),
        clarity=average("clarity"),
        examples=average("examples"),
    )


def calculate_final_score(answer_records: Iterable[dict]) -> int:
    records = [record for record in answer_records if record.get("evaluation")]
    if not records:
        return 0
    return round(sum(record["evaluation"].score for record in records) / len(records))


def calculate_final_report(
    answer_records: Iterable[dict],
    target_role: str,
) -> InterviewReport:
    records = list(answer_records)
    dimensions = calculate_dimension_scores(records)
    overall = calculate_final_score(records)

    strengths: List[str] = []
    improvements: List[str] = []
    topics: set[str] = set()
    for record in records:
        evaluation = record.get("evaluation")
        if not evaluation:
            continue
        strengths.extend(evaluation.strengths)
        improvements.extend(evaluation.improvements)

    dimensions_map = dimensions.model_dump()
    weakest = min(dimensions_map, key=dimensions_map.get)
    topic_labels = {
        "relevance": "Answer relevance and direct question coverage",
        "role_knowledge": f"{target_role} role knowledge",
        "clarity": "Structured and concise communication",
        "examples": "Project examples and measurable evidence",
    }
    topics.add(topic_labels[weakest])

    unique_strengths = list(dict.fromkeys(strengths))[:5]
    unique_improvements = list(dict.fromkeys(improvements))[:5]
    if not unique_strengths:
        unique_strengths = ["You completed the interview and showed willingness to practise."]
    if not unique_improvements:
        unique_improvements = ["Continue practising clear, evidence-based answers."]

    summary = (
        f"Your practice interview for {target_role} produced an overall score of "
        f"{overall}/100. Use the rubric feedback below to guide your next practice."
    )
    return InterviewReport(
        overall_score=overall,
        dimension_scores=dimensions,
        strengths=unique_strengths,
        improvement_areas=unique_improvements,
        recommended_topics=sorted(topics),
        summary=summary,
    )
