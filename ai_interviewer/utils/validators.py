from __future__ import annotations

import re
from typing import Tuple


def validate_candidate_name(name: str) -> Tuple[bool, str]:
    name = name.strip()
    if not name:
        return False, "Please enter your name."
    if len(name) > 100:
        return False, "Name must be 100 characters or fewer."
    if re.search(r"[<>]", name):
        return False, "Name contains unsupported characters."
    return True, name


def validate_target_role(role: str) -> Tuple[bool, str]:
    role = role.strip()
    if not role:
        return False, "Please enter a target job role."
    if len(role) > 150:
        return False, "Target role must be 150 characters or fewer."
    if re.search(r"[<>]", role):
        return False, "Target role contains unsupported characters."
    return True, role


def validate_answer(answer: str) -> Tuple[bool, str]:
    answer = answer.strip()
    if not answer:
        return False, "Please enter an answer."
    if len(answer) > 5000:
        return False, "Answer must be 5,000 characters or fewer."
    return True, answer
