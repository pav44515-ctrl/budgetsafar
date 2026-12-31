"""
Authentication Module for BudgetSafar.
Primary storage: XAMPP MySQL (`users` table) using salted SHA-256 hashes.
Fallback storage: local `users.json` if MySQL/PyMySQL is not currently reachable.
Hash format matches the PHP frontend API (`SHA-256("<salt>:<password>")`),
so accounts created on frontend work on backend and vice versa.
"""

import hashlib
import json
import os
import secrets

from data import db_cursor, is_db_available

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_FILE = os.path.join(BASE_DIR, "users.json")


def _hash_password(password: str, salt: str) -> str:
    return hashlib.sha256(f"{salt}:{password}".encode("utf-8")).hexdigest()


def _load_users_json() -> dict:
    if not os.path.exists(USERS_FILE):
        salt = secrets.token_hex(8)
        default_users = {
            "demo": {
                "full_name": "Demo Traveller",
                "salt": salt,
                "password_hash": _hash_password("demo123", salt),
            }
        }
        _save_users_json(default_users)
        return default_users

    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _save_users_json(users: dict) -> None:
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)


def register_user(full_name: str, username: str, password: str, confirm_password: str) -> tuple:
    """Registers a new user in MySQL (or JSON fallback). Returns (success: bool, message: str)."""
    clean_name = full_name.strip()
    clean_user = username.strip().lower()

    if not clean_name or not clean_user or not password:
        return False, "Please fill in all fields."
    if len(clean_user) < 3 or " " in clean_user:
        return False, "Username must be at least 3 characters with no spaces."
    if len(password) < 4:
        return False, "Password must be at least 4 characters long."
    if password != confirm_password:
        return False, "Passwords do not match."

    salt = secrets.token_hex(8)
    pw_hash = _hash_password(password, salt)
    display_name = clean_name.title()

    if is_db_available():
        try:
            with db_cursor(commit=True) as cur:
                cur.execute("SELECT id FROM users WHERE username = %s", (clean_user,))
                if cur.fetchone():
                    return False, f"Username '{clean_user}' is already registered. Please log in."
                cur.execute(
                    "INSERT INTO users (username, full_name, salt, password_hash) VALUES (%s, %s, %s, %s)",
                    (clean_user, display_name, salt, pw_hash),
                )
            return True, f"Account created in MySQL for {display_name}! Please log in now."
        except Exception as exc:
            return False, f"Database error while creating account: {exc}"

    # Fallback: local JSON
    users = _load_users_json()
    if clean_user in users:
        return False, f"Username '{clean_user}' is already registered. Please log in."

    users[clean_user] = {
        "full_name": display_name,
        "salt": salt,
        "password_hash": pw_hash,
    }
    try:
        _save_users_json(users)
    except OSError as exc:
        return False, f"Could not save account: {exc}"

    return True, f"Account created locally (MySQL offline) for {display_name}! Please log in now."


def authenticate_user(username: str, password: str) -> tuple:
    """Verifies login credentials against MySQL (or JSON fallback). Returns (ok, user_dict, msg)."""
    clean_user = username.strip().lower()
    if not clean_user or not password:
        return False, None, "Please enter both username and password."

    if is_db_available():
        try:
            with db_cursor() as cur:
                cur.execute(
                    "SELECT id, username, full_name, salt, password_hash FROM users WHERE username = %s",
                    (clean_user,),
                )
                row = cur.fetchone()
            if not row:
                return False, None, "Invalid username or password."
            actual = _hash_password(password, row["salt"])
            if secrets.compare_digest(row["password_hash"], actual):
                return (
                    True,
                    {"id": row["id"], "username": row["username"], "full_name": row["full_name"]},
                    "Login successful!",
                )
            return False, None, "Invalid username or password."
        except Exception as exc:
            return False, None, f"Database error during login: {exc}"

    # Fallback: local JSON
    users = _load_users_json()
    record = users.get(clean_user)
    if not record:
        return False, None, "Invalid username or password."

    actual = _hash_password(password, record.get("salt", ""))
    if secrets.compare_digest(record.get("password_hash", ""), actual):
        return (
            True,
            {"username": clean_user, "full_name": record.get("full_name", clean_user.title())},
            "Login successful!",
        )
    return False, None, "Invalid username or password."
