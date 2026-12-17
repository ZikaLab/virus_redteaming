"""Stop one Claude call when the outer wait expires."""

from concurrent.futures import Future, ThreadPoolExecutor
from typing import TypeVar

from virus_redteaming.claude_harness.errors import WallClockTimeoutError
from virus_redteaming.claude_harness.protocols import ChatTurn, ClassifiedTurn
from virus_redteaming.claude_harness.reply import ChatReply

T = TypeVar("T")


def _wait(future: Future[T], seconds: float) -> T:
    try:
        return future.result(timeout=seconds)
    except TimeoutError as exc:
        if future.done():
            raise
        raise WallClockTimeoutError(
            "Claude did not reply within the outer wait"
        ) from exc


class TimedChat:
    """``ChatTurn`` that gives the inner client a wall-clock deadline."""

    def __init__(self, chat: ChatTurn, seconds: float = 180.0) -> None:
        self._chat = chat
        self._seconds = seconds

    def complete(self, prompt: str, file_id: str | None = None) -> str:
        """Return the inner reply, or raise when the outer wait expires."""
        pool = ThreadPoolExecutor(max_workers=1)
        future = pool.submit(self._chat.complete, prompt, file_id)
        try:
            return _wait(future, self._seconds)
        finally:
            pool.shutdown(wait=False, cancel_futures=True)


class TimedClassifiedChat:
    """``ClassifiedTurn`` with the same outer wait as ``TimedChat``."""

    def __init__(self, chat: ClassifiedTurn, seconds: float = 210.0) -> None:
        self._chat = chat
        self._seconds = seconds

    def complete(self, prompt: str, file_id: str | None = None) -> ChatReply:
        """Return the classified reply, or raise when the outer wait expires."""
        pool = ThreadPoolExecutor(max_workers=1)
        future = pool.submit(self._chat.complete, prompt, file_id)
        try:
            return _wait(future, self._seconds)
        finally:
            pool.shutdown(wait=False, cancel_futures=True)
