from __future__ import annotations

from pathlib import Path

import streamlit as st

from ai_interviewer.auth_views import render_landing, render_login, render_signup
from ai_interviewer.utils.session import end_authenticated_session


INTERVIEWER_AVATAR_PATH = (
    Path(__file__).resolve().parent / "assets" / "interviewer_avatar.png"
)


st.set_page_config(
    page_title="AI Interviewer",
    page_icon=":material/psychology:",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def initialize_session():
    st.session_state.setdefault("auth_view", "landing")
    st.session_state.setdefault("account_email", None)
    st.session_state.setdefault("is_demo_mode", False)
    st.session_state.setdefault("page", "welcome")
    st.session_state.setdefault("candidate_name", "")
    st.session_state.setdefault("target_role", "")
    st.session_state.setdefault("consent", False)
    st.session_state.setdefault("resume_profile", None)
    st.session_state.setdefault("questions", [])
    st.session_state.setdefault("answers", [])
    st.session_state.setdefault("current_question_index", 0)
    st.session_state.setdefault("interviewer_typed_question_id", None)


def render_dashboard():
    candidate_name = st.session_state.get("candidate_name", "")
    greeting = f"Welcome back, {candidate_name}" if candidate_name else "Welcome back"

    st.badge("PRACTICE DASHBOARD", color="blue")
    intro, interviewer = st.columns([1.4, 0.8], gap="large")
    with intro:
        st.title(greeting)
        st.subheader("Make your next interview feel familiar.")
        st.write(
            "Practise for your target role with questions grounded in your resume, "
            "then review clear feedback you can act on."
        )
        st.button(
            "Start a practice interview",
            type="primary",
            icon=":material/arrow_forward:",
            on_click=_start_interview,
        )
        st.caption("Practice feedback only. It is not a hiring decision.")

    with interviewer:
        with st.container(border=True):
            st.image(
                str(INTERVIEWER_AVATAR_PATH),
                width=104,
                alt="Alric, your mock interview host",
            )
            st.subheader("Meet Alric")
            st.write("Your calm, role-focused practice interviewer.")

    st.subheader("Your practice, at a glance")
    feature_columns = st.columns(3)
    with feature_columns[0].container(border=True, height="stretch"):
        st.markdown(":material/timer:")
        st.markdown("**About five minutes**")
        st.caption("A focused session with one question at a time.")
    with feature_columns[1].container(border=True, height="stretch"):
        st.markdown(":material/description:")
        st.markdown("**Grounded in your resume**")
        st.caption("Practise discussing skills and projects relevant to your role.")
    with feature_columns[2].container(border=True, height="stretch"):
        st.markdown(":material/insights:")
        st.markdown("**Feedback you can use**")
        st.caption("Review answer-level feedback and choose a next step.")


def _start_interview() -> None:
    page = "setup" if st.session_state.get("is_demo_mode", False) else "candidate"
    st.session_state.page = page


def _set_interview_page(page: str) -> None:
    st.session_state.page = page


def render_app_topbar() -> None:
    brand, actions = st.columns([1.5, 1], vertical_alignment="center")
    with brand:
        st.markdown("### :material/psychology: AI Interviewer")
    with actions:
        with st.container(horizontal=True, horizontal_alignment="right"):
            st.button(
                "Dashboard",
                icon=":material/dashboard:",
                type="tertiary",
                key="topbar_dashboard",
                on_click=_set_interview_page,
                args=("welcome",),
            )
            if st.session_state.is_demo_mode:
                with st.popover("Demo session", icon=":material/person:"):
                    st.caption("Using the sample candidate profile.")
                    st.button(
                        "Exit demo",
                        icon=":material/logout:",
                        key="topbar_exit_demo",
                        on_click=end_authenticated_session,
                        width="stretch",
                    )
            else:
                with st.popover("Account", icon=":material/account_circle:"):
                    st.caption(st.session_state.account_email)
                    st.button(
                        "Sign out",
                        icon=":material/logout:",
                        key="topbar_sign_out",
                        on_click=end_authenticated_session,
                        width="stretch",
                    )


def render_interview_page(page: str):
    if page == "welcome":
        render_dashboard()
        return

    mapping = {
        "candidate": ("1_Candidate_Details.py", "candidate_details"),
        "resume": ("2_Resume_Review.py", "resume_review"),
        "setup": ("3_Interview_Setup.py", "interview_setup"),
        "text": ("4_Text_Interview.py", "text_interview"),
        "video": ("5_Video_Interview.py", "video_interview"),
        "report": ("6_Interview_Report.py", "interview_report"),
    }
    if page not in mapping:
        st.session_state.page = "welcome"
        st.rerun()
        return

    import importlib.util

    file_name, module_name = mapping[page]
    path = Path(__file__).parent / "pages" / file_name
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load interview page: {file_name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.render()


def main():
    initialize_session()

    if not st.session_state.account_email and not st.session_state.is_demo_mode:
        auth_view = st.session_state.auth_view
        if auth_view == "login":
            render_login()
        elif auth_view == "signup":
            render_signup()
        else:
            render_landing()
        return

    render_app_topbar()
    if st.session_state.is_demo_mode:
        st.info(
            "Demo mode uses a sample candidate profile and local question/evaluation "
            "fallbacks. Demo answers are not sent to Groq or saved to an account."
        )
    render_interview_page(st.session_state.page)


if __name__ == "__main__":
    main()
