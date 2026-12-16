import time
from pathlib import Path

import streamlit as st

from ai_interviewer.config import get_settings
from ai_interviewer.services.evaluation_service import evaluate_answer
from ai_interviewer.services.groq_service import GroqService
from ai_interviewer.services.interview_service import get_next_question
from ai_interviewer.utils.validators import validate_answer


INTERVIEWER_AVATAR_PATH = (
    Path(__file__).resolve().parents[1] / "assets" / "interviewer_avatar.png"
)


def _render_interviewer_message(message: str, *, typing: bool = False) -> None:
    with st.chat_message("assistant", avatar=str(INTERVIEWER_AVATAR_PATH)):
        st.caption("Alric · Interviewer")
        if typing:
            with st.spinner("Alric is typing...", show_time=False):
                time.sleep(1.5)
        st.markdown(message)


def render():
    st.subheader("4. Interview with Alric", icon=":material/forum:")

    questions = st.session_state.get("questions", [])
    index = st.session_state.get("current_question_index", 0)
    answers = st.session_state.get("answers", [])

    if index >= len(questions):
        st.session_state.page = "report"
        st.rerun()
        return

    question = get_next_question(questions, index)
    for record in answers:
        _render_interviewer_message(record["question"])
        with st.chat_message("user", avatar=":material/person:"):
            st.caption(st.session_state.get("candidate_name") or "You")
            st.markdown(record["answer_text"])

    should_type = (
        st.session_state.get("interviewer_typed_question_id")
        != question.question_id
    )
    _render_interviewer_message(question.question, typing=should_type)
    if should_type:
        st.session_state.interviewer_typed_question_id = question.question_id

    st.progress((index + 1) / len(questions))
    st.caption(
        f"Question {index + 1} of {len(questions)} · "
        f"{question.category.replace('_', ' ').title()}"
    )

    answer_key = f"answer_{question.question_id}"
    answer = st.text_area(
        "Your answer",
        key=answer_key,
        height=170,
        max_chars=5000,
        placeholder="Explain your answer, reasoning and, where relevant, a project example...",
    )

    col_submit, col_end = st.columns([1, 1])
    with col_submit:
        submitted = st.button("Submit answer", type="primary", use_container_width=True)
    with col_end:
        ended = st.button("End interview", use_container_width=True)

    if ended:
        st.session_state.page = "report"
        st.rerun()

    if submitted:
        valid, answer_result = validate_answer(answer)
        if not valid:
            st.error(answer_result)
            return

        with st.spinner("Evaluating your answer..."):
            settings = get_settings()
            groq = GroqService(
                None
                if st.session_state.get("is_demo_mode", False)
                else settings.groq_api_key,
                settings.groq_model,
                settings.request_timeout,
            )
            try:
                evaluation = evaluate_answer(
                    question,
                    answer_result,
                    st.session_state.target_role,
                    groq,
                )
                answers.append(
                    {
                        "question_id": question.question_id,
                        "question": question.question,
                        "category": question.category,
                        "answer_text": answer_result,
                        "evaluation": evaluation,
                    }
                )
                st.session_state.answers = answers
                st.session_state.current_question_index = index + 1
                st.rerun()
            except Exception as exc:
                st.error(str(exc))

if __name__ == "__main__":
    render()
