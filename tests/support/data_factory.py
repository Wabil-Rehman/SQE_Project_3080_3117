"""Helpers that generate unique test data so tests never collide."""
import uuid

DEFAULT_PASSWORD = "Passw0rd!"


def unique_suffix():
    return uuid.uuid4().hex[:8]


def unique_username(prefix="user"):
    return f"{prefix}_{unique_suffix()}"


def email_for(username):
    return f"{username}@example.com"
