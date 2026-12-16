import sqlite3

import pytest

from ai_interviewer.auth_service import (
    AccountAlreadyExistsError,
    AccountValidationError,
    create_account,
    normalize_email,
    verify_credentials,
)


def test_email_is_normalized_and_validated():
    assert normalize_email("  Person@Example.com ") == "person@example.com"
    with pytest.raises(AccountValidationError):
        normalize_email("not-an-email")


def test_create_account_and_verify_exact_credentials(tmp_path):
    database_path = tmp_path / "accounts.sqlite3"
    password = "correct horse battery staple"

    saved_email = create_account(
        "Student@Example.com",
        password,
        database_path,
    )

    assert saved_email == "student@example.com"
    assert verify_credentials(
        "STUDENT@example.com",
        password,
        database_path,
    )
    assert not verify_credentials(
        "student@example.com",
        "incorrect horse battery staple",
        database_path,
    )
    assert not verify_credentials(
        "another@example.com",
        password,
        database_path,
    )
    with sqlite3.connect(database_path) as connection:
        stored_hash = connection.execute(
            "SELECT password_hash FROM accounts WHERE email = ?",
            (saved_email,),
        ).fetchone()[0]
    assert password not in stored_hash


def test_account_email_is_unique_case_insensitively(tmp_path):
    database_path = tmp_path / "accounts.sqlite3"
    create_account("student@example.com", "a long enough secure passphrase", database_path)

    with pytest.raises(AccountAlreadyExistsError):
        create_account("STUDENT@example.com", "another long enough passphrase", database_path)


def test_password_length_is_validated(tmp_path):
    with pytest.raises(AccountValidationError):
        create_account("student@example.com", "short", tmp_path / "accounts.sqlite3")
