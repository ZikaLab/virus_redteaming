"""One classified model reply. The ping path does not use this record."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ChatReply:
    """Text plus the finish reason the red-team graph stores."""

    text: str
    stop_reason: str
    refusal_category: str
    refusal_explanation: str
