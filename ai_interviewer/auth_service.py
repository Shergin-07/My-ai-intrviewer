from __future__ import annotations

import base64
import hashlib
import hmac
import os
import re
import sqlite3
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


PASSWORD_MIN_LENGTH = 12
PASSWORD_MAX_LENGTH = 128
PASSWORD_HASH_ITERATIONS = 600_000
EMAIL_PATTERN = re.compile(
    r"(?=.{3,254}$)[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@"
    r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+"
)


class AccountAlreadyExistsError(ValueError):
    pass


class AccountValidationError(ValueError):
    pass


class AuthStorageError(RuntimeError):
    pass


def normalize_email(email: str) -> str:
    normalized = email.strip().casefold()
    if not EMAIL_PATTERN.fullmatch(normalized):
        raise AccountValidationError("Enter a valid email address.")
    if ".." in normalized.split("@", 1)[0]:
        raise AccountValidationError("Enter a valid email address.")
    return normalized


def validate_password(password: str) -> None:
    if len(password) < PASSWORD_MIN_LENGTH:
        raise AccountValidationError(
            f"Password must be at least {PASSWORD_MIN_LENGTH} characters."
        )
    if len(password) > PASSWORD_MAX_LENGTH:
        raise AccountValidationError(
            f"Password must be {PASSWORD_MAX_LENGTH} characters or fewer."
        )


def _database_path(database_path: str | Path | None = None) -> Path:
    configured = database_path or os.getenv("AUTH_DATABASE_PATH")
    if configured:
        return Path(configured).expanduser().resolve()
    return Path(__file__).resolve().parents[1] / ".data" / "accounts.sqlite3"


def _connect(database_path: str | Path | None = None) -> sqlite3.Connection:
    path = _database_path(database_path)
    connection = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA busy_timeout = 10000")
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                password_salt TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                password_iterations INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.commit()
        return connection
    except sqlite3.Error as exc:
        if connection is not None:
            connection.close()
        raise AuthStorageError(
            "Account storage is unavailable. Check the database file and try again."
        ) from exc


def _derive_password_hash(password: str, salt: bytes, iterations: int) -> bytes:
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
        dklen=32,
    )


def create_account(
    email: str,
    password: str,
    database_path: str | Path | None = None,
) -> str:
    normalized_email = normalize_email(email)
    validate_password(password)
    salt = os.urandom(16)
    password_hash = _derive_password_hash(
        password,
        salt,
        PASSWORD_HASH_ITERATIONS,
    )
    encoded_salt = base64.urlsafe_b64encode(salt).decode("ascii")

    connection = _connect(database_path)
    try:
        connection.execute(
            """
            INSERT INTO accounts (
                email, password_salt, password_hash, password_iterations
            ) VALUES (?, ?, ?, ?)
            """,
            (
                normalized_email,
                encoded_salt,
                password_hash.hex(),
                PASSWORD_HASH_ITERATIONS,
            ),
        )
        connection.commit()
    except sqlite3.IntegrityError as exc:
        raise AccountAlreadyExistsError(
            "An account with this email already exists. Please log in."
        ) from exc
    except sqlite3.Error as exc:
        raise AuthStorageError(
            "Account storage is unavailable. Check the database file and try again."
        ) from exc
    finally:
        connection.close()

    return normalized_email


def verify_credentials(
    email: str,
    password: str,
    database_path: str | Path | None = None,
) -> bool:
    try:
        normalized_email = normalize_email(email)
    except AccountValidationError:
        normalized_email = ""

    connection = _connect(database_path)
    try:
        account = connection.execute(
            """
            SELECT password_salt, password_hash, password_iterations
            FROM accounts
            WHERE email = ?
            """,
            (normalized_email,),
        ).fetchone()
    except sqlite3.Error as exc:
        raise AuthStorageError(
            "Account storage is unavailable. Check the database file and try again."
        ) from exc
    finally:
        connection.close()

    if account is None:
        salt = bytes(16)
        expected_hash = bytes(32)
        iterations = PASSWORD_HASH_ITERATIONS
    else:
        salt = base64.urlsafe_b64decode(account["password_salt"].encode("ascii"))
        expected_hash = bytes.fromhex(account["password_hash"])
        iterations = int(account["password_iterations"])

    if len(password) > PASSWORD_MAX_LENGTH:
        return False
    actual_hash = _derive_password_hash(password, salt, iterations)
    return account is not None and hmac.compare_digest(actual_hash, expected_hash)
