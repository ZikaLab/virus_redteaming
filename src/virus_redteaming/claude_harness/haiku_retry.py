"""Repeat one Haiku call once after ``max_tokens``."""

from virus_redteaming.claude_harness.protocols import ClassifiedRunner
from virus_redteaming.claude_harness.reply import ChatReply

HAIKU_DEFAULT_MAX_TOKENS = 16384
HAIKU_RETRY_MAX_TOKENS = 24576
HAIKU_NO_RETRY_OUTER_SECONDS = 210.0
HAIKU_RETRY_OUTER_SECONDS = 390.0


class HaikuRetry:
    """``ClassifiedRunner`` that retries one ``max_tokens`` reply at 24576."""

    def __init__(
        self,
        first: ClassifiedRunner,
        retry: ClassifiedRunner,
    ) -> None:
        self._first = first
        self._retry = retry

    def run(self, prompt: str, file_id: str | None = None) -> ChatReply:
        """Return the first reply, or the one raised retry after ``max_tokens``."""
        reply = self._first.run(prompt, file_id)
        if reply.stop_reason != "max_tokens":
            return reply
        return self._retry.run(prompt, file_id)
