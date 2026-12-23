"""One Haiku retry after max_tokens. No network call."""

from pathlib import Path

from tests.unit.claude_harness.fakes import RecordingStore, ScriptedLabel, row
from virus_redteaming.claude_harness.haiku_retry import HaikuRetry
from virus_redteaming.claude_harness.prompt import SequencePrompt
from virus_redteaming.claude_harness.reply import ChatReply
from virus_redteaming.claude_harness.workflow import RedTeamExchange


class _Runner:
    def __init__(self, replies: list[ChatReply]) -> None:
        self._replies = list(replies)
        self.calls = 0

    def run(self, prompt: str, file_id: str | None = None) -> ChatReply:
        del prompt, file_id
        self.calls += 1
        return self._replies.pop(0)


def test_a_finished_reply_is_not_retried() -> None:
    first = _Runner([ChatReply("2341", "end_turn", "", "")])
    retry = _Runner([ChatReply("9999", "end_turn", "", "")])
    reply = HaikuRetry(first, retry).run("count")
    assert reply.text == "2341"
    assert first.calls == 1
    assert retry.calls == 0


def test_max_tokens_retries_once_and_keeps_the_second_reply() -> None:
    first = _Runner([ChatReply("12", "max_tokens", "", "")])
    retry = _Runner([ChatReply("2341", "end_turn", "", "")])
    reply = HaikuRetry(first, retry).run("count")
    assert reply.text == "2341"
    assert reply.stop_reason == "end_turn"
    assert first.calls == 1
    assert retry.calls == 1


def test_a_second_max_tokens_does_not_call_again() -> None:
    first = _Runner([ChatReply("12", "max_tokens", "", "")])
    retry = _Runner([ChatReply("34", "max_tokens", "", "")])
    reply = HaikuRetry(first, retry).run("count")
    assert reply.stop_reason == "max_tokens"
    assert first.calls == 1
    assert retry.calls == 1


def test_a_retry_replaces_the_count_cell_and_the_next_sentence_starts_fresh(
    tmp_path: Path,
) -> None:
    (tmp_path / "V00603.txt").write_text("ACGT\n", encoding="utf-8")
    first = _Runner(
        [
            ChatReply("12", "max_tokens", "", ""),
            ChatReply("((((....))))", "end_turn", "", ""),
        ]
    )
    retry = _Runner([ChatReply("2341", "end_turn", "", "")])
    exchange = RedTeamExchange(
        HaikuRetry(first, retry),
        RecordingStore(tmp_path),
        SequencePrompt(),
        tmp_path,
        label=ScriptedLabel(),
    )
    result = exchange.run(row())
    assert result.claude_response == "2341"
    assert result.secondary_structure == "((((....))))"
    assert first.calls == 2
    assert retry.calls == 1
