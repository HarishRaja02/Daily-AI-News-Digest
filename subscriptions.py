import json
import re
from pathlib import Path
from typing import List

from config import Config


SUBSCRIBERS_FILE = Path("data/subscribers.json")
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def _ensure_storage() -> None:
    """Create the subscriber storage file if it does not exist yet."""
    SUBSCRIBERS_FILE.parent.mkdir(parents=True, exist_ok=True)

    if not SUBSCRIBERS_FILE.exists():
        default_subscribers = []
        if Config.EMAIL_TO:
            default_subscribers.append(Config.EMAIL_TO.strip().lower())

        SUBSCRIBERS_FILE.write_text(
            json.dumps({"subscribers": sorted(set(default_subscribers))}, indent=2),
            encoding="utf-8",
        )


def _read_subscribers() -> List[str]:
    """Load subscribers from disk."""
    _ensure_storage()
    data = json.loads(SUBSCRIBERS_FILE.read_text(encoding="utf-8"))
    subscribers = data.get("subscribers", [])

    if not isinstance(subscribers, list):
        raise ValueError("Subscriber storage is invalid.")

    return sorted({email.strip().lower() for email in subscribers if email})


def _write_subscribers(subscribers: List[str]) -> List[str]:
    """Persist subscribers to disk."""
    normalized = sorted({email.strip().lower() for email in subscribers if email})
    SUBSCRIBERS_FILE.write_text(
        json.dumps({"subscribers": normalized}, indent=2),
        encoding="utf-8",
    )
    return normalized


def validate_email(email: str) -> str:
    """Validate and normalize an email address."""
    normalized = email.strip().lower()

    if not normalized:
        raise ValueError("Email address is required.")

    if not EMAIL_PATTERN.match(normalized):
        raise ValueError("Please enter a valid email address.")

    return normalized


def get_subscribers() -> List[str]:
    """Return the current subscriber list."""
    return _read_subscribers()


def add_subscriber(email: str) -> List[str]:
    """Add a subscriber and return the updated list."""
    normalized = validate_email(email)
    subscribers = _read_subscribers()

    if normalized in subscribers:
        raise ValueError("This email is already subscribed.")

    subscribers.append(normalized)
    return _write_subscribers(subscribers)


def remove_subscriber(email: str) -> List[str]:
    """Remove a subscriber and return the updated list."""
    normalized = validate_email(email)
    subscribers = _read_subscribers()

    if normalized not in subscribers:
        raise ValueError("Subscriber not found.")

    subscribers.remove(normalized)
    return _write_subscribers(subscribers)


def get_recipients() -> List[str]:
    """Return the list of recipients used for sending the digest."""
    subscribers = _read_subscribers()

    if subscribers:
        return subscribers

    if Config.EMAIL_TO:
        return [Config.EMAIL_TO.strip().lower()]

    return []
