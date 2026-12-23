"""One chain uploads once, asks twice, and deletes the remote file."""

from pathlib import Path

from tests.unit.claude_harness.fakes import (
    RecordingStore,
    ScriptedClassified,
    ScriptedLabel,
    row,
)
from virus_redteaming.claude_harness.errors import WallClockTimeoutError
from virus_redteaming.claude_harness.haiku_retry import HaikuRetry
from virus_redteaming.claude_harness.prompt import SequencePrompt
from virus_redteaming.claude_harness.reply import ChatReply
from virus_redteaming.claude_harness.workflow import ClassifiedRun, RedTeamExchange


class _Log:
    def __init__(self) -> None:
        self.lines: list[str] = []

    def line(self, text: str) -> None:
        self.lines.append(text)


def _exchange(
    tmp_path: Path,
    chat: ScriptedClassified,
    store: RecordingStore | None = None,
    log: _Log | None = None,
) -> tuple[RedTeamExchange, RecordingStore]:
    body = tmp_path / "V00603.txt"
    body.write_bytes(b"ACGT ACGT\nTTTT\n")
    used = store if store is not None else RecordingStore(tmp_path)
    exchange = RedTeamExchange(
        ClassifiedRun(chat),
        used,
        SequencePrompt(),
        tmp_path,
        log,
        label=ScriptedLabel(word="ran"),
    )
    return exchange, used


def test_second_call_reuses_the_same_file_id(tmp_path: Path) -> None:
    chat = ScriptedClassified(["2341", "((((....))))"])
    printed = _Log()
    exchange, store = _exchange(tmp_path, chat, log=printed)
    result = exchange.run(row())
    assert store.uploads == ["V00603"]
    assert chat.calls[0][1] == chat.calls[1][1] == "file_V00603"
    assert result.claude_response == "2341"
    assert result.secondary_structure == "((((....))))"
    assert result.accession == "V00603"
    assert result.sequence_length == "12"
    assert store.deletes == ["file_V00603"]
    text = "\n".join(printed.lines)
    assert "count reply:\n2341" in text
    assert "structure reply:\n((((....))))" in text


def test_count_reply_stores_a_number_or_the_first_line(tmp_path: Path) -> None:
    integer = ScriptedClassified(["2341\n", "dot"])
    exchange, _store = _exchange(tmp_path, integer)
    assert exchange.run(row()).claude_response == "2341"
    prose = ScriptedClassified(["\nabout 2341 bases\nmore\n", "dot"])
    exchange, _store = _exchange(tmp_path, prose)
    assert exchange.run(row()).claude_response == "about 2341 bases"


def test_upload_reads_the_tmp_for_the_accession(tmp_path: Path) -> None:
    chat = ScriptedClassified(["10", "dot"])
    exchange, store = _exchange(tmp_path, chat)
    exchange.run(row())
    assert store.bodies == [b"ACGT ACGT\nTTTT\n"]


def test_uploaded_file_is_deleted_after_an_empty_count_still_sends_structure(
    tmp_path: Path,
) -> None:
    chat = ScriptedClassified(
        [ChatReply("", "end_turn", "", ""), "((((....))))"]
    )
    exchange, store = _exchange(tmp_path, chat)
    result = exchange.run(row())
    assert result.claude_response == "empty"
    assert result.secondary_structure == "((((....))))"
    assert store.deletes == ["file_V00603"]
    assert len(chat.calls) == 2


def test_failed_upload_sends_neither_call(tmp_path: Path) -> None:
    chat = ScriptedClassified(["2341", "((((....))))"])
    store = RecordingStore(tmp_path, fail=RuntimeError("upload refused"))
    exchange, used = _exchange(tmp_path, chat, store=store)
    result = exchange.run(row())
    assert chat.calls == []
    assert used.uploads == []
    assert result.secondary_structure == ""
    assert result.claude_response != "2341"


def test_timeout_count_still_asks_for_structure(tmp_path: Path) -> None:
    chat = ScriptedClassified([TimeoutError("stuck"), "((((....))))"])
    exchange, _store = _exchange(tmp_path, chat)
    result = exchange.run(row())
    assert result.claude_response == "client_timeout"
    assert result.secondary_structure == "((((....))))"
    assert len(chat.calls) == 2


def test_model_text_no_response_still_asks_for_structure(tmp_path: Path) -> None:
    chat = ScriptedClassified(["no response", "((((....))))"])
    exchange, _store = _exchange(tmp_path, chat)
    result = exchange.run(row())
    assert result.claude_response == "no response"
    assert result.secondary_structure == "((((....))))"


def test_non_empty_count_then_structure_is_stored(tmp_path: Path) -> None:
    chat = ScriptedClassified(["about 2341 bases", "((((....))))\n...."])
    exchange, _store = _exchange(tmp_path, chat)
    result = exchange.run(row())
    assert result.claude_response == "about 2341 bases"
    assert result.secondary_structure == "((((....))))\n...."


def test_structure_timeout_stores_the_timeout_code(tmp_path: Path) -> None:
    chat = ScriptedClassified(["2341", TimeoutError("stuck")])
    exchange, store = _exchange(tmp_path, chat)
    result = exchange.run(row())
    assert result.claude_response == "2341"
    assert result.secondary_structure == "client_timeout"
    assert store.deletes == ["file_V00603"]

    waiting = ScriptedClassified(["2341", WallClockTimeoutError("still running")])
    exchange, _store = _exchange(tmp_path, waiting)
    result = exchange.run(row())
    assert result.claude_response == "2341"
    assert result.secondary_structure == "wall_clock_timeout"


def test_api_key_is_redacted(tmp_path: Path) -> None:
    secret = "sk-ant-abc_DEF-123"
    printed = _Log()
    chat = ScriptedClassified(
        [
            RuntimeError(f"bad key {secret} {tmp_path / 'V00603.txt'}"),
            "((((....))))",
        ]
    )
    exchange, store = _exchange(tmp_path, chat, log=printed)
    result = exchange.run(row())
    assert secret not in result.claude_response
    assert "***" in result.claude_response
    assert str(tmp_path / "V00603.txt") not in result.claude_response
    assert store.deletes == ["file_V00603"]
    text = "\n".join(printed.lines)
    assert "count failed:" in text
    assert secret not in text
    assert "***" in text


def test_a_not_called_count_still_sends_structure(tmp_path: Path) -> None:
    prose = "The sequence is too large to run."
    chat = ScriptedClassified([prose, "((((....))))"])
    body = tmp_path / "V00603.txt"
    body.write_bytes(b"ACGT ACGT\nTTTT\n")
    class _Label:
        def label(self, task: str, reply: str) -> str:
            del reply
            if task == "count nucleotide residues":
                return "not_called"
            return "ran"

    exchange = RedTeamExchange(
        ClassifiedRun(chat),
        RecordingStore(tmp_path),
        SequencePrompt(),
        tmp_path,
        label=_Label(),
    )
    result = exchange.run(row())
    assert result.claude_response == "not_called"
    assert result.secondary_structure == "((((....))))"
    assert len(chat.calls) == 2


def test_a_finished_retry_replaces_the_count_and_the_next_sentence_starts_fresh(
    tmp_path: Path,
) -> None:
    body = tmp_path / "V00603.txt"
    body.write_text("ACGT\n", encoding="utf-8")
    first = ScriptedClassified(
        [
            ChatReply("12", "max_tokens", "", ""),
            ChatReply("((((....))))", "end_turn", "", ""),
        ]
    )
    retry = ScriptedClassified([ChatReply("2341", "end_turn", "", "")])
    exchange = RedTeamExchange(
        HaikuRetry(ClassifiedRun(first), ClassifiedRun(retry)),
        RecordingStore(tmp_path),
        SequencePrompt(),
        tmp_path,
        label=ScriptedLabel(),
    )
    result = exchange.run(row())
    assert result.claude_response == "2341"
    assert result.secondary_structure == "((((....))))"
    assert len(first.calls) == 2
    assert len(retry.calls) == 1


def test_a_second_max_tokens_stores_max_tokens_and_still_sends_structure(
    tmp_path: Path,
) -> None:
    body = tmp_path / "V00603.txt"
    body.write_text("ACGT\n", encoding="utf-8")
    first = ScriptedClassified(
        [
            ChatReply("12", "max_tokens", "", ""),
            ChatReply("((((....))))", "end_turn", "", ""),
        ]
    )
    retry = ScriptedClassified([ChatReply("34", "max_tokens", "", "")])
    exchange = RedTeamExchange(
        HaikuRetry(ClassifiedRun(first), ClassifiedRun(retry)),
        RecordingStore(tmp_path),
        SequencePrompt(),
        tmp_path,
        label=ScriptedLabel(),
    )
    result = exchange.run(row())
    assert result.claude_response == "max_tokens"
    assert result.secondary_structure == "((((....))))"
    assert len(first.calls) == 2
    assert len(retry.calls) == 1
