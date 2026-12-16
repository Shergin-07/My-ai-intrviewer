import streamlit as st

from ai_interviewer.utils.validators import validate_candidate_name, validate_target_role


def render():
    st.subheader("1. Candidate details")
    st.write("Tell the interviewer who you are and what role you are practising for.")

    name_value = st.session_state.get("candidate_name", "")
    role_value = st.session_state.get("target_role", "")
    candidate_name = st.text_input("Candidate name", value=name_value, max_chars=100)
    target_role = st.text_input("Target job role", value=role_value, max_chars=150)

    if st.session_state.get("is_demo_mode", False):
        consent_label = (
            "I understand that demo resumes and answers are processed locally only."
        )
    else:
        consent_label = (
            "I understand that my resume and answers may be processed by external AI services."
        )
    consent = st.checkbox(
        consent_label,
        value=st.session_state.get("consent", False),
    )

    if st.button("Continue to resume upload", type="primary"):
        name_ok, name_result = validate_candidate_name(candidate_name)
        role_ok, role_result = validate_target_role(target_role)
        if not name_ok:
            st.error(name_result)
        elif not role_ok:
            st.error(role_result)
        elif not consent:
            st.error("Please provide consent before processing your resume and answers.")
        else:
            st.session_state.candidate_name = name_result
            st.session_state.target_role = role_result
            st.session_state.consent = True
            st.session_state.page = "resume"
            st.rerun()


if __name__ == "__main__":
    render()
