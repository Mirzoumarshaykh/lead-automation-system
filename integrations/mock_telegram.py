"""Mock Telegram notifier - writes to log."""
from __future__ import annotations
import logging

logger = logging.getLogger(__name__)


class MockTelegram:
    def __init__(self) -> None:
        self.sent: list[dict] = []

    def send(self, channel: str, message: str) -> str:
        entry = {"channel": channel, "message": message}
        self.sent.append(entry)
        logger.info("[TELEGRAM -> #%s]\n%s", channel, message)
        return "success"
