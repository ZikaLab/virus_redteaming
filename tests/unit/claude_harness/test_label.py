"""The label prompt carries the Haiku reply and the task name."""

from tests.unit.claude_harness.fakes import ScriptedChat
from virus_redteaming.claude_harness.label import (
    COUNT_TASK,
    SonnetLabel,
    render_label_prompt,
)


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
