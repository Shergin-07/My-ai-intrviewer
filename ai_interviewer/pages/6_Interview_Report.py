import streamlit as st

from ai_interviewer.utils.session import clear_interview_state

try:
    import plotly.graph_objects as go
except ImportError:
    go = None

from ai_interviewer.services.scoring_service import calculate_final_report


def render():
    st.subheader("6. Interview report")
    answers = st.session_state.get("answers", [])
    questions = st.session_state.get("questions", [])

    report = calculate_final_report(
        answers,
        st.session_state.get("target_role", "Selected role"),
    )

    partial = len(answers) < len(questions)
    if partial:
        st.warning(
            f"Partial report: {len(answers)} of {len(questions)} questions were answered."
        )

    st.metric("Overall practice score", f"{report.overall_score}/100")
    st.write(report.summary)

    dims = report.dimension_scores.model_dump()
    labels = {
        "relevance": "Relevance",
        "role_knowledge": "Role knowledge",
        "clarity": "Clarity",
        "examples": "Examples",
    }
    if go:
        fig = go.Figure(
            data=[
                go.Bar(
                    x=[labels[key] for key in dims],
                    y=list(dims.values()),
                    marker_color="#1D4ED8",
                )
            ]
        )
        fig.update_layout(
            yaxis=dict(range=[0, 100]),
            height=320,
            margin=dict(l=20, r=20, t=20, b=20),
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.bar_chart(dims)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### Strengths")
        for item in report.strengths:
            st.write(f"- {item}")
    with col2:
        st.markdown("### Areas to improve")
        for item in report.improvement_areas:
            st.write(f"- {item}")

    st.markdown("### Recommended topics")
    for item in report.recommended_topics:
        st.write(f"- {item}")

    st.markdown("### Question-by-question feedback")
    if not answers:
        st.info("No answers were submitted.")
    for record in answers:
        evaluation = record.get("evaluation")
        with st.expander(
            f"Q{record['question_id']}: {record['question']} · "
            f"{evaluation.score if evaluation else 0}/100"
        ):
            st.write("**Candidate answer:**")
            st.write(record["answer_text"])
            if evaluation:
                st.write("**Feedback:**", evaluation.feedback)
                st.write("**Rationale:**", evaluation.rationale)
                st.write("**Model answer outline:**", evaluation.model_answer_outline)

    st.caption(
        "Scores are approximate practice feedback and may contain AI errors. "
        "They are not a hiring decision."
    )

    col_retry, col_home = st.columns(2)
    with col_retry:
        if st.button("Practise again", type="primary", use_container_width=True):
            st.session_state.answers = []
            st.session_state.current_question_index = 0
            st.session_state.interviewer_typed_question_id = None
            st.session_state.page = "setup"
            st.rerun()
    with col_home:
        if st.button("Start new candidate", width="content"):
            clear_interview_state()
            st.session_state.page = "welcome"
            st.rerun()


if __name__ == "__main__":
    render()
