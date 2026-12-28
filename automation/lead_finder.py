"""Lead research helpers.

This module intentionally avoids scraping behind logins, bypassing restrictions,
or fabricating contact details. Add a compliant provider/API adapter here.
"""
from urllib.parse import urlparse

def validate_website(url: str) -> bool:
    try:
        parsed = urlparse(url.strip())
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc)
    except Exception:
        return False

def normalize_public_email(email: str) -> str:
    return email.strip().lower()
