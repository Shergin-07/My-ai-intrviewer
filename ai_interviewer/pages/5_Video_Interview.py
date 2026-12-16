import streamlit as st
import streamlit.components.v1 as components

from ai_interviewer.config import get_settings
from ai_interviewer.services.avatar_service import AvatarService


def render():
    st.subheader("5. Video avatar interview")
    settings = get_settings()

    st.warning(
        "Microphone and camera use require explicit browser permission. "
        "Beyond Presence integration must be verified before a live avatar session."
    )

    service = AvatarService(
        settings.beyond_api_key,
        settings.beyond_agent_id,
        settings.beyond_embed_url,
    )
    session = service.start_session()

    if not session.available:
        st.error(session.message)
        if st.button("Switch to text interview", type="primary"):
            st.session_state.interview_mode = "text"
            st.session_state.current_question_index = 0
            st.session_state.answers = []
            st.session_state.page = "text"
            st.rerun()
        if st.button("Return to setup"):
            st.session_state.page = "setup"
            st.rerun()
        return

    components.iframe(session.embed_url, height=520, scrolling=False)
    st.info(
        "The application keeps interview questions, answers and evaluation in Python. "
        "End the provider session before leaving this screen."
    )

    if st.button("End avatar interview"):
        service.stop_session()
        st.session_state.page = "report"
        st.rerun()


if __name__ == "__main__":
    render()
