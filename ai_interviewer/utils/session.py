from __future__ import annotations

import streamlit as st

from ai_interviewer.models.schemas import ResumeProfile


INTERVIEW_STATE_KEYS = (
    "page",
    "candidate_name",
    "target_role",
    "consent",
    "resume_profile",
    "resume_name",
    "resume_text",
    "questions",
    "answers",
    "current_question_index",
    "interview_mode",
    "interviewer_typed_question_id",
)


def clear_interview_state() -> None:
    for key in INTERVIEW_STATE_KEYS:
        if key in st.session_state:
            del st.session_state[key]
    for key in list(st.session_state.keys()):
        if key.startswith("answer_"):
            del st.session_state[key]


def activate_account(email: str) -> None:
    clear_interview_state()
    st.session_state.account_email = email
    st.session_state.is_demo_mode = False
    st.session_state.auth_view = "app"
    st.session_state.page = "welcome"


def activate_demo() -> None:
    clear_interview_state()
    st.session_state.account_email = None
    st.session_state.is_demo_mode = True
    st.session_state.auth_view = "app"
    st.session_state.candidate_name = "Demo Candidate"
    st.session_state.target_role = "Junior Python Developer"
    st.session_state.consent = False
    st.session_state.resume_profile = ResumeProfile(
        skills=["Python", "SQL", "Git"],
        technologies=["Python", "SQL", "Git"],
        education=["B.Tech in Computer Science (sample profile)"],
        projects=[
            "A sample task-tracker API built with Python and SQLite for practice."
        ],
    )
    st.session_state.questions = []
    st.session_state.answers = []
    st.session_state.current_question_index = 0
    st.session_state.page = "welcome"


def end_authenticated_session() -> None:
    clear_interview_state()
    for key in (
        "login_error",
        "signup_error",
        "login_email",
        "login_password",
        "signup_email",
        "signup_password",
        "signup_password_confirm",
    ):
        if key in st.session_state:
            del st.session_state[key]
    st.session_state.account_email = None
    st.session_state.is_demo_mode = False
    st.session_state.auth_view = "landing"
    st.session_state.page = "welcome"
