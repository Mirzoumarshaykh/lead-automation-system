"""Mock email source that reads sample emails from data/sample_emails/."""
from __future__ import annotations
from pathlib import Path

_SAMPLES_DIR = Path(__file__).parent.parent / "data" / "sample_emails"
_index = 0
_emails: list[Path] = []


def _load() -> None:
    global _emails
    if not _emails:
        _emails = sorted(_SAMPLES_DIR.glob("*.txt"))


def next_email() -> str | None:
    """Return the text of the next sample email, cycling through all."""
    global _index
    _load()
    if not _emails:
        return None
    path = _emails[_index % len(_emails)]
    _index += 1
    return path.read_text(encoding="utf-8")


def reset() -> None:
    global _index, _emails
    _index = 0
    _emails = []
