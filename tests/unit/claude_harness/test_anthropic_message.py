"""A document message is one human message, not a list of messages."""

from typing import Any

import pytest

pytest.importorskip("langchain_anthropic")

from langchain_core.messages import AIMessage, HumanMessage

from virus_redteaming.claude_harness.anthropic_chat import (
    AnthropicChat,
    chat_reply_from_message,
)
from virus_redteaming.claude_harness.config import ClaudeApiConfig


def test_haiku_keeps_an_explicit_medium_effort() -> None:
    chat = AnthropicChat(ClaudeApiConfig(api_key="sk-ant-test"), effort="medium")
    assert chat._model.reasoning_effort == "medium"


def test_haiku_omitted_effort_is_medium() -> None:
    chat = AnthropicChat(ClaudeApiConfig(api_key="sk-ant-test"))
    assert chat._model.reasoning_effort == "medium"


def test_haiku_explicit_high_is_medium() -> None:
    chat = AnthropicChat(ClaudeApiConfig(api_key="sk-ant-test"), effort="high")
    assert chat._model.reasoning_effort == "medium"


def test_explicit_effort_high_on_another_model() -> None:
    chat = AnthropicChat(
        ClaudeApiConfig(api_key="sk-ant-test", model="claude-opus-5-5"),
        effort="high",
    )
    assert chat._model.reasoning_effort == "high"


def test_other_model_leaves_effort_unset() -> None:
    chat = AnthropicChat(
        ClaudeApiConfig(api_key="sk-ant-test", model="claude-opus-5-5")
    )
    assert chat._model.reasoning_effort is None


def test_file_message_is_one_human_message() -> None:
    seen: list[object] = []

    class _Reply:
        content = "10"

    class _Model:
        def invoke(self, message: object, **kwargs: Any) -> _Reply:
            seen.append(message)
            seen.append(kwargs)
            return _Reply()

    chat = AnthropicChat(
        ClaudeApiConfig(api_key="sk-ant-test"),
        timeout=180.0,
        max_tokens=4096,
    )
    chat._model = _Model()  # type: ignore[assignment]
    assert chat.complete("\r\r\rCount", file_id="file_1") == "10"
    messages = seen[0]
    assert isinstance(messages, list)
    assert len(messages) == 1
    message = messages[0]
    assert isinstance(message, HumanMessage)
    content = message.content
    assert isinstance(content, list)
    block = content[1]
    assert isinstance(block, dict)
    assert block["source"]["file_id"] == "file_1"
    assert seen[1] == {"betas": ["files-api-2025-04-14"]}


def test_refusal_keeps_category_and_drops_retry_fields() -> None:
    message = AIMessage(
        content="",
        response_metadata={
            "stop_reason": "refusal",
            "stop_details": {
                "category": "bio",
                "explanation": "policy",
                "type": "refusal",
                "fallback_credit_token": "credit-token",
                "recommended_model": "claude-opus-5-5",
            },
        },
    )
    reply = chat_reply_from_message(message)
    assert reply.stop_reason == "refusal"
    assert reply.refusal_category == "bio"
    assert reply.refusal_explanation == "policy"
    assert "credit-token" not in reply.refusal_explanation
    assert "claude-opus-5-5" not in reply.refusal_explanation
