"""Opus count client. The fold client lives in ``fold.py``."""

from virus_redteaming.claude_harness.anthropic_chat import (
    AnthropicChat,
    ClassifiedAnthropicChat,
)
from virus_redteaming.claude_harness.config import ClaudeApiConfig
from virus_redteaming.claude_harness.timed_chat import TimedClassifiedChat

OPUS_MODEL = "claude-opus-5-5"
OPUS_MAX_TOKENS = 4096
OPUS_CLIENT_TIMEOUT = 180.0
OPUS_OUTER_SECONDS = 210.0


def build_opus_chat(config: ClaudeApiConfig) -> TimedClassifiedChat:
    """Count client: Opus at effort medium, 4096 tokens, and both deadlines.

    ``ANTHROPIC_MODEL`` does not change the model. The outer wait is 210
    seconds. Each request still has the 180-second client deadline.
    """
    pinned = ClaudeApiConfig(
        api_key=config.api_key,
        model=OPUS_MODEL,
        workspace_id=config.workspace_id,
    )
    chat = AnthropicChat(
        pinned,
        timeout=OPUS_CLIENT_TIMEOUT,
        max_tokens=OPUS_MAX_TOKENS,
        effort="medium",
    )
    return TimedClassifiedChat(
        ClassifiedAnthropicChat(chat),
        seconds=OPUS_OUTER_SECONDS,
    )
