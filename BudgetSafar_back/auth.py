"""
Simple Local Authentication Module for BudgetSafar.
Syllabus-friendly: uses built-in json, os, hashlib, secrets, and try/except (no pandas, no extra packages).
Stores salted SHA-256 password hashes inside users.json.
"""

import hashlib
import json
import os
import secrets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_FILE = os.path.join(BASE_DIR, "users.json")


def _hash_password(password: str, salt: str) -> str:
    return hashlib.sha256(f"{salt}:{password}".encode("utf-8")).hexdigest()


def _load_users() -> dict:
    """Loads registered users from users.json, seeding a default demo account on first run."""
    if not os.path.exists(USERS_FILE):
        salt = secrets.token_hex(8)
        default_users = {
            "demo": {
                "full_name": "Demo Traveller",
                "salt": salt,
                "password_hash": _hash_password("demo123", salt),
            }
        }
        _save_users(default_users)
        return default_users

    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _save_users(users: dict) -> None:
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)


def register_user(full_name: str, username: str, password: str, confirm_password: str) -> tuple:
    """Registers a new user. Returns (success: bool, message: str)."""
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

    users = _load_users()
    if clean_user in users:
        return False, f"Username '{clean_user}' is already registered. Please log in."

    salt = secrets.token_hex(8)
    users[clean_user] = {
        "full_name": clean_name.title(),
        "salt": salt,
        "password_hash": _hash_password(password, salt),
    }
    try:
        _save_users(users)
    except OSError as exc:
        return False, f"Could not save account: {exc}"

    return True, f"Account created for {clean_name.title()}! Please log in now."


def authenticate_user(username: str, password: str) -> tuple:
    """Verifies login credentials. Returns (success: bool, user_dict_or_none, message: str)."""
    clean_user = username.strip().lower()
    if not clean_user or not password:
        return False, None, "Please enter both username and password."

    users = _load_users()
    record = users.get(clean_user)
    if not record:
        return False, None, "Invalid username or password."

    expected = record.get("password_hash", "")
    salt = record.get("salt", "")
    actual = _hash_password(password, salt)

    if secrets.compare_digest(expected, actual):
        return True, {"username": clean_user, "full_name": record.get("full_name", clean_user.title())}, "Login successful!"
    return False, None, "Invalid username or password."
