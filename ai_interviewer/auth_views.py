from __future__ import annotations

import streamlit as st

from ai_interviewer.auth_service import (
    AccountAlreadyExistsError,
    AuthStorageError,
    AccountValidationError,
    create_account,
    verify_credentials,
)
from ai_interviewer.utils.session import activate_account, activate_demo


def _navigate_auth(view: str) -> None:
    st.session_state.auth_view = view
    for key in ("auth_error", "login_error", "signup_error"):
        if key in st.session_state:
            del st.session_state[key]


def _brand() -> None:
    st.markdown("## :material/psychology: AI Interviewer")


def _demo_button(key: str = "try_demo") -> None:
    st.button(
        "Try Demo",
        key=key,
        icon=":material/preview:",
        width="stretch",
        on_click=activate_demo,
    )


def render_landing() -> None:
    header_left, header_actions = st.columns([1.3, 1], vertical_alignment="center")
    with header_left:
        _brand()
    with header_actions:
        login_col, signup_col = st.columns(2)
        login_col.button(
            "Log in",
            key="landing_login",
            width="stretch",
            on_click=_navigate_auth,
            args=("login",),
        )
        signup_col.button(
            "Create account",
            key="landing_signup",
            type="primary",
            width="stretch",
            on_click=_navigate_auth,
            args=("signup",),
        )

    st.space("large")
    hero_copy, preview = st.columns([1.15, 0.85], gap="large")
    with hero_copy:
        st.badge("INTERVIEW PRACTICE, BUILT AROUND YOU", color="blue")
        st.title("Walk into your next interview with a plan.")
        st.write(
            "Practise for the role you want with a resume-aware mock interview, "
            "then get clear feedback on what to strengthen next. Text mode works "
            "without extra setup; video mode depends on provider configuration."
        )
        action_col, demo_col = st.columns(2)
        action_col.button(
            "Create your account",
            key="landing_primary_signup",
            type="primary",
            icon=":material/arrow_forward:",
            width="stretch",
            on_click=_navigate_auth,
            args=("signup",),
        )
        with demo_col:
            _demo_button("landing_try_demo")
        st.caption("Practice feedback only. Not a hiring decision.")

    with preview:
        with st.container(border=True):
            st.caption("A clearer next step")
            st.subheader("Your practice scorecard")
            st.metric("Practice score", "78 / 100", border=True)
            st.write("**What you did well**")
            st.write(":material/check_circle: Explained your approach clearly")
            st.write(":material/check_circle: Connected your answer to a project")
            st.write("**Next focus**")
            st.write("Add measurable outcomes and role-specific detail.")
            st.caption("Illustrative preview · your feedback depends on your answers")

    st.space("large")
    st.subheader("A focused way to prepare")
    feature_columns = st.columns(3)
    features = [
        (
            ":material/description:",
            "Grounded in your resume",
            "Use your skills and projects as context for practice questions.",
        ),
        (
            ":material/chat:",
            "One question at a time",
            "Work through a short interview at a pace that feels manageable.",
        ),
        (
            ":material/insights:",
            "Feedback you can use",
            "Review answer-level feedback and choose a practical next step.",
        ),
    ]
    for column, (icon, heading, body) in zip(feature_columns, features):
        with column.container(border=True, height="stretch"):
            st.markdown(icon)
            st.subheader(heading)
            st.write(body)

    st.space("large")
    st.subheader("How it works")
    with st.container(border=True):
        steps = st.columns(3)
        for column, number, title, detail in zip(
            steps,
            ("01", "02", "03"),
            ("Set your direction", "Take the interview", "Plan what to improve"),
            (
                "Enter a target role and share a text-based PDF resume.",
                "Answer role-focused questions in the text interview.",
                "Review your scorecard, strengths, and recommended practice.",
            ),
        ):
            with column:
                st.caption(number)
                st.markdown(f"**{title}**")
                st.write(detail)

    st.space("large")
    with st.container(border=True):
        cta_text, cta_actions = st.columns([1.5, 1], vertical_alignment="center")
        with cta_text:
            st.subheader("Make your next practice session count.")
            st.write("Create an account or explore the app in demo mode.")
        with cta_actions:
            _demo_button("landing_footer_demo")

    st.caption(
        "Your account is stored locally for this project. Interview scores are "
        "approximate practice feedback and may contain AI errors."
    )


def render_login() -> None:
    left, right = st.columns([1, 1], gap="large")
    with left:
        _brand()
        st.space("large")
        st.badge("WELCOME BACK", color="blue")
        st.title("Pick up where your practice begins.")
        st.write(
            "Log in to enter your interview workspace. You can also try the app "
            "without creating an account."
        )
        st.markdown(
            "- :material/lock: Passwords are stored as salted hashes\n"
            "- :material/visibility: Interview answers stay in your active session\n"
            "- :material/science: Practice feedback is not a hiring decision"
        )

    with right:
        with st.container(border=True):
            st.subheader("Log in")
            with st.form("login_form", clear_on_submit=False):
                email = st.text_input("Email address", key="login_email")
                password = st.text_input(
                    "Password",
                    type="password",
                    key="login_password",
                )
                submitted = st.form_submit_button(
                    "Log in",
                    type="primary",
                    icon=":material/login:",
                    width="stretch",
                )
            if submitted:
                try:
                    if verify_credentials(email, password):
                        activate_account(email.strip().casefold())
                        st.rerun()
                    st.session_state.login_error = "Email or password is incorrect."
                except AuthStorageError as exc:
                    st.session_state.login_error = str(exc)

            if st.session_state.get("login_error"):
                st.error(st.session_state.login_error)

            st.caption("New here?")
            st.button(
                "Create an account",
                key="login_to_signup",
                width="stretch",
                on_click=_navigate_auth,
                args=("signup",),
            )
            st.space("small")
            _demo_button("login_try_demo")

    st.button(
        "Back to home",
        key="login_back",
        on_click=_navigate_auth,
        args=("landing",),
    )


def render_signup() -> None:
    left, right = st.columns([1, 1], gap="large")
    with left:
        _brand()
        st.space("large")
        st.badge("START PRACTISING", color="blue")
        st.title("Create a space for your next step.")
        st.write(
            "Your account lets you enter the interview app. Interview answers "
            "and resumes are not saved to your account database."
        )
        st.markdown(
            "- :material/person_add: One account per email address\n"
            "- :material/encrypted: Passwords are never stored as plain text\n"
            "- :material/bolt: Or try the sample interview without signing up"
        )

    with right:
        with st.container(border=True):
            st.subheader("Create your account")
            with st.form("signup_form", clear_on_submit=False):
                email = st.text_input("Email address", key="signup_email")
                password = st.text_input(
                    "Password",
                    type="password",
                    key="signup_password",
                    help="Use at least 12 characters.",
                )
                confirm = st.text_input(
                    "Confirm password",
                    type="password",
                    key="signup_password_confirm",
                )
                submitted = st.form_submit_button(
                    "Create account",
                    type="primary",
                    icon=":material/person_add:",
                    width="stretch",
                )

            if submitted:
                try:
                    if password != confirm:
                        raise AccountValidationError("Passwords do not match.")
                    saved_email = create_account(email, password)
                    activate_account(saved_email)
                    st.rerun()
                except (
                    AccountAlreadyExistsError,
                    AccountValidationError,
                    AuthStorageError,
                ) as exc:
                    st.session_state.signup_error = str(exc)

            if st.session_state.get("signup_error"):
                st.error(st.session_state.signup_error)

            st.caption("Already have an account?")
            st.button(
                "Log in",
                key="signup_to_login",
                width="stretch",
                on_click=_navigate_auth,
                args=("login",),
            )
            st.space("small")
            _demo_button("signup_try_demo")

    st.button(
        "Back to home",
        key="signup_back",
        on_click=_navigate_auth,
        args=("landing",),
    )
