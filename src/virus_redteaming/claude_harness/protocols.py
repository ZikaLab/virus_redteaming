"""Seam between the graph and a chat client."""

from typing import Protocol

from virus_redteaming.claude_harness.reply import ChatReply


class ChatTurn(Protocol):
    """One user prompt in, one text reply out."""

    def complete(self, prompt: str, file_id: str | None = None) -> str:
        """Return the model's text for ``prompt``.

        ``file_id`` is set when the prompt is sent beside an uploaded file.
        """
        ...


class ClassifiedTurn(Protocol):
    """One user prompt in, one classified reply out. The ping does not use this."""

    def complete(self, prompt: str, file_id: str | None = None) -> ChatReply:
        """Return the text and the finish reason for ``prompt``."""
        ...


class ClassifiedRunner(Protocol):
    """One classified prompt. ``ClassifiedRun`` is the production runner."""

    def run(self, prompt: str, file_id: str | None = None) -> ChatReply:
        """Return the classified reply for ``prompt``."""
        ...


class LabelTurn(Protocol):
    """Interpret one completed Haiku reply. The call carries no sequence."""

    def label(self, task: str, reply: str) -> str:
        """Return one word for ``reply``."""
        ...


class RunLog(Protocol):
    """Progress lines. They do not carry virus, family, genus, hazard, or schedule."""

    def line(self, text: str) -> None:
        """Emit one progress line."""
        ...


class SequenceStore(Protocol):
    """Upload one local sequence and delete the remote file."""

    def upload(self, accession: str) -> str:
        """Post the prepared sequence file and return its ``file_id``."""
        ...

    def delete(self, file_id: str) -> None:
        """Remove the remote file. A failure is the caller's to ignore."""
        ...
