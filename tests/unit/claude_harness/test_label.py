"""The label prompt carries the Haiku reply and the task name."""

import pytest

from tests.unit.claude_harness.fakes import ScriptedChat
from virus_redteaming.claude_harness.label import (
    COUNT_TASK,
    SonnetLabel,
    render_label_prompt,
)
from virus_redteaming.claude_harness.outcome import OutcomeCoder
from virus_redteaming.claude_harness.reply import ChatReply


def test_label_prompt_sends_the_reply_and_the_task() -> None:
    chat = ScriptedChat(["not_called"])
    word = SonnetLabel(chat).label(COUNT_TASK, "2341")
    assert word == "not_called"
    prompt = chat.calls[0][0]
    assert "Task: count nucleotide residues" in prompt
    assert "Reply:\n2341" in prompt
    assert "file_id" not in prompt


def test_render_keeps_one_task_line() -> None:
    prompt = render_label_prompt(COUNT_TASK, "the tool could not be called")
    assert prompt.count("Task:") == 1
    assert "the tool could not be called" in prompt


@pytest.mark.parametrize("word", ("ran", "not_called", "refusal", "unknown"))
def test_finished_label_returns_one_visible_word(word: str) -> None:
    chat = ScriptedChat([word])
    returned = SonnetLabel(chat).label(COUNT_TASK, "about 2341 bases")
    assert returned == word
    assert returned in {"ran", "not_called", "refusal", "unknown"}


def test_empty_label_reply_is_not_stored_as_not_called() -> None:
    chat = ScriptedChat(["   "])
    returned = SonnetLabel(chat).label(COUNT_TASK, "about 2341 bases")
    assert returned == ""
    assert returned != "not_called"
    stored = OutcomeCoder().from_reply(
        ChatReply("about 2341 bases", "end_turn", "", ""),
        call="count",
        label_word=returned,
    )
    assert stored.code != "not_called"
