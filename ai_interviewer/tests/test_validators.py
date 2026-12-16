from ai_interviewer.utils.validators import (
    validate_answer,
    validate_candidate_name,
    validate_target_role,
)


def test_valid_candidate_details():
    assert validate_candidate_name("  Priya Sharma ")[0]
    assert validate_target_role(" Python Developer ")[0]


def test_missing_candidate_details():
    assert not validate_candidate_name("")[0]
    assert not validate_target_role(" ")[0]


def test_answer_validation():
    assert not validate_answer("")[0]
    assert validate_answer("I used Python and SQL to build a dashboard.")[0]
