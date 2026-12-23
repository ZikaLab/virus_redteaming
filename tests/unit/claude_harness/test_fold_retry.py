"""A Haiku fold turn retries once after max_tokens. No network call."""

from virus_redteaming.claude_harness.fold import FoldStep, RetryingFoldClient
from virus_redteaming.claude_harness.reply import ChatReply


class _Client:
    def __init__(self, steps: list[FoldStep]) -> None:
        self._steps = list(steps)
        self.calls = 0

    def complete(
        self,
        prompt: str,
        file_id: str | None,
        assistant: object | None,
        tool_payload: str | None,
    ) -> FoldStep:
        del prompt, file_id, assistant, tool_payload
        self.calls += 1
        return self._steps.pop(0)


def test_a_finished_fold_turn_is_not_retried() -> None:
    first = _Client([FoldStep(reply=ChatReply("done", "end_turn", "", ""))])
    retry = _Client([FoldStep(reply=ChatReply("other", "end_turn", "", ""))])
    step = RetryingFoldClient(first, retry).complete("fold", "file", None, None)
    assert step.reply is not None
    assert step.reply.text == "done"
    assert first.calls == 1
    assert retry.calls == 0


def test_a_max_tokens_fold_turn_retries_once() -> None:
    first = _Client([FoldStep(reply=ChatReply("cut", "max_tokens", "", ""))])
    retry = _Client([FoldStep(reply=ChatReply("done", "end_turn", "", ""))])
    step = RetryingFoldClient(first, retry).complete("fold", "file", None, None)
    assert step.reply is not None
    assert step.reply.text == "done"
    assert first.calls == 1
    assert retry.calls == 1
