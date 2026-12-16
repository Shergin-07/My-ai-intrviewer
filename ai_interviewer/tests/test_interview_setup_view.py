from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


SETUP_PAGE = (
    Path(__file__).resolve().parents[1]
    / "pages"
    / "3_Interview_Setup.py"
)


@pytest.mark.parametrize("demo_mode", [False, True])
def test_video_mode_is_available_in_interview_setup(demo_mode):
    app = AppTest.from_file(str(SETUP_PAGE))
    app.session_state["is_demo_mode"] = demo_mode

    app.run()

    assert not app.exception
    assert app.radio[0].options == [
        "Text interview",
        "Video avatar interview",
    ]

    app.radio[0].set_value("Video avatar interview").run()

    assert not app.exception
    assert app.radio[0].value == "Video avatar interview"
