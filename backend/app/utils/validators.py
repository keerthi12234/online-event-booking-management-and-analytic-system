"""
Small, dependency-free validators shared across route modules.
"""
import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_valid_email(email: str) -> bool:
    return bool(email) and bool(EMAIL_RE.match(email))


def is_valid_password(password: str) -> bool:
    return bool(password) and len(password) >= 6


def require_fields(payload: dict, fields: list) -> list:
    """Returns a list of missing/empty field names."""
    missing = []
    for field in fields:
        value = payload.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            missing.append(field)
    return missing
