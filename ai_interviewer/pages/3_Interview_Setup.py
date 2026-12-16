import streamlit as st

from ai_interviewer.config import get_settings
from ai_interviewer.services.groq_service import GroqService
from ai_interviewer.services.interview_service import generate_interview_questions


def render():
    st.subheader("3. Interview setup")
    settings = get_settings()

    demo_mode = st.session_state.get("is_demo_mode", False)
    if demo_mode:
        st.caption(
            "Demo mode keeps question generation and answer evaluation local. "
            "Video mode still requires a configured avatar provider."
        )
    mode = st.radio(
        "Interview mode",
        ["Text interview", "Video avatar interview"],
        horizontal=True,
        key="interview_mode_selection",
    )
    if mode == "Video avatar interview" and not (
        settings.beyond_api_key and settings.beyond_embed_url
    ):
        st.info(
            "Video mode is available to select, but Beyond Presence is not configured. "
            "The video screen will explain the limitation and let you switch to text."
        )
    difficulty = st.selectbox(
        "Difficulty",
        ["Beginner", "Intermediate", "Advanced"],
        index=1,
    )
    question_count = st.slider(
        "Number of questions",
        min_value=3,
        max_value=min(10, settings.max_question_count),
        value=6,
    )

    st.caption(
        "The interview is for practice only. Resume text and responses may be sent "
        "to Groq when a Groq API key is configured."
    )

    if st.button("Start interview", type="primary"):
        with st.spinner("Preparing your personalised question plan..."):
            try:
                groq = GroqService(
                    None if demo_mode else settings.groq_api_key,
                    settings.groq_model,
                    settings.request_timeout,
                )
                questions = generate_interview_questions(
                    st.session_state.target_role,
                    st.session_state.resume_profile,
                    difficulty.lower(),
                    question_count,
                    groq,
                )
                st.session_state.questions = questions
                st.session_state.answers = []
                st.session_state.current_question_index = 0
                st.session_state.interviewer_typed_question_id = None
                st.session_state.interview_mode = (
                    "video" if mode.startswith("Video") else "text"
                )
                st.session_state.page = "video" if mode.startswith("Video") else "text"
                st.rerun()
            except Exception as exc:
                st.error(str(exc))


if __name__ == "__main__":
    render()
