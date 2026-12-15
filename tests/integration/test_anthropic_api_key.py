"""Live check that ANTHROPIC_API_KEY is accepted before a red-team run.

A placeholder or rejected key must fail this test. It must not be skipped
when a non-empty invalid value is present in the environment.
"""

from __future__ import annotations

import os
import re

import pytest

pytestmark = pytest.mark.network

_REQUIRED_WORKSPACE = "wrkspc_01SKxYL9oWZK1HJ22rqUMpPD"
_FORBIDDEN_WORKSPACE = "wrkspc_01XGSSzjFKaRXzKvo2Br4SeZ"
_AUTH_FAILURE = re.compile(
    r"401|authentication_error|invalid x-api-key",
    re.IGNORECASE,
)


def test_anthropic_api_key_accepts_a_short_live_call() -> None:
    """Load the key as the harness does, then make one cheap Messages call."""
    from dotenv import load_dotenv

    from virus_redteaming.claude_harness.anthropic_chat import AnthropicChat
    from virus_redteaming.claude_harness.config import (
        API_KEY_ENV,
        DEFAULT_MODEL,
        ClaudeApiConfig,
    )
    from virus_redteaming.claude_harness.errors import redact_client_error

    load_dotenv(override=True)
    raw_key = os.environ.get(API_KEY_ENV, "").strip()
    if not raw_key:
        pytest.skip(f"{API_KEY_ENV} is unset")

    raw_workspace = os.environ.get("ANTHROPIC_WORKSPACE_ID", "").strip()
    if raw_workspace == _FORBIDDEN_WORKSPACE:
        pytest.fail(
            f"ANTHROPIC_WORKSPACE_ID is {_FORBIDDEN_WORKSPACE}, "
            f"which belongs to a different account; use {_REQUIRED_WORKSPACE}"
        )
    workspace_id = raw_workspace or _REQUIRED_WORKSPACE
    if workspace_id != _REQUIRED_WORKSPACE:
        pytest.fail(
            f"ANTHROPIC_WORKSPACE_ID is {workspace_id!r}; "
            f"expected {_REQUIRED_WORKSPACE}"
        )

    config = ClaudeApiConfig(
        api_key=raw_key,
        model=DEFAULT_MODEL,
        workspace_id=workspace_id,
    )
    chat = AnthropicChat(config, timeout=60.0, max_tokens=16)
    try:
        reply = chat.complete("Reply with the single word pong.")
    except Exception as exc:
        detail = redact_client_error(exc)
        if _AUTH_FAILURE.search(detail):
            pytest.fail(
                "Anthropic rejected ANTHROPIC_API_KEY "
                f"(authentication failure): {detail}"
            )
        raise

    assert reply.strip(), "Claude returned an empty reply"
    assert not _AUTH_FAILURE.search(reply), reply
