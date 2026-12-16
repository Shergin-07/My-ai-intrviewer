import streamlit as st

from ai_interviewer.auth_views import _navigate_auth
from ai_interviewer.utils.session import activate_demo


class FakeSessionState(dict):
    def __getattr__(self, key):
        try:
            return self[key]
        except KeyError as exc:
            raise AttributeError(key) from exc

    def __setattr__(self, key, value):
        self[key] = value


def test_auth_navigation_callback_changes_view_and_clears_errors(monkeypatch):
    state = FakeSessionState(
        auth_view="landing",
        auth_error="old error",
        login_error="old login error",
        signup_error="old signup error",
    )
    monkeypatch.setattr(st, "session_state", state)

    _navigate_auth("signup")

    assert state["auth_view"] == "signup"
    assert "auth_error" not in state
    assert "login_error" not in state
    assert "signup_error" not in state


def test_demo_callback_enters_sample_dashboard(monkeypatch):
    state = FakeSessionState(
        account_email="person@example.com",
        is_demo_mode=False,
        page="welcome",
        candidate_name="Old candidate",
        answer_1="stale answer",
        interviewer_typed_question_id=4,
    )
    monkeypatch.setattr(st, "session_state", state)

    activate_demo()

    assert state["is_demo_mode"] is True
    assert state["account_email"] is None
    assert state["auth_view"] == "app"
    assert state["page"] == "welcome"
    assert state["candidate_name"] == "Demo Candidate"
    assert "answer_1" not in state
    assert "interviewer_typed_question_id" not in state
