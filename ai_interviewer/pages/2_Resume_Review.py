import streamlit as st

from ai_interviewer.config import get_settings
from ai_interviewer.services.groq_service import GroqService
from ai_interviewer.services.profile_service import extract_resume_profile
from ai_interviewer.services.resume_service import extract_pdf_text, validate_resume


def render():
    st.subheader("2. Upload and review your resume")
    settings = get_settings()
    demo_mode = st.session_state.get("is_demo_mode", False)
    uploaded = st.file_uploader("Upload PDF resume", type=["pdf"])

    if uploaded is not None:
        file_bytes = uploaded.getvalue()
        valid, message = validate_resume(uploaded.name, file_bytes, settings.max_resume_mb)
        if not valid:
            st.error(message)
            return

        st.success(message)
        if st.session_state.get("resume_name") != uploaded.name:
            with st.spinner("Reading and analysing your resume..."):
                try:
                    resume_text = extract_pdf_text(file_bytes)
                    groq = GroqService(
                        None if demo_mode else settings.groq_api_key,
                        settings.groq_model,
                        settings.request_timeout,
                    )
                    profile = extract_resume_profile(
                        resume_text,
                        groq,
                        settings.max_resume_chars,
                    )
                    st.session_state.resume_profile = profile
                    st.session_state.resume_name = uploaded.name
                    st.session_state.resume_text = resume_text[:settings.max_resume_chars]
                except Exception as exc:
                    st.session_state.resume_profile = None
                    st.error(str(exc))
                    return

    profile = st.session_state.get("resume_profile")
    if profile is None:
        st.info("Select a text-based PDF to continue.")
        return

    if demo_mode:
        st.info("Demo mode keeps resume analysis local and does not send data to Groq.")
    elif not settings.groq_api_key:
        st.warning(
            "Groq is not configured. The app is showing a local resume summary and "
            "will use transparent demo interview/evaluation logic."
        )

    st.markdown("### Extracted resume summary")
    col1, col2 = st.columns(2)
    with col1:
        st.write("**Education**")
        st.write(profile.education or ["Not found"])
        st.write("**Skills**")
        st.write(profile.skills or ["Not found"])
        st.write("**Technologies**")
        st.write(profile.technologies or ["Not found"])
    with col2:
        st.write("**Experience**")
        st.write(profile.experience or ["Not found"])
        st.write("**Projects**")
        st.write(profile.projects or ["Not found"])
        st.write("**Certifications**")
        st.write(profile.certifications or ["Not found"])

    st.caption(
        "Review the extracted details. The app does not verify resume claims and "
        "will not fabricate missing information."
    )
    if st.button("Continue to interview setup", type="primary"):
        st.session_state.page = "setup"
        st.rerun()


if __name__ == "__main__":
    render()
