"""Anthropic messages client behind ``ChatTurn``."""

from typing import Literal

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import BaseMessage, HumanMessage
from pydantic import SecretStr

from virus_redteaming.claude_harness.config import DEFAULT_MODEL, ClaudeApiConfig
from virus_redteaming.claude_harness.reply import ChatReply

_BETA = "files-api-2025-04-14"
_HAIKU_EFFORT: Literal["medium"] = "medium"


class AnthropicChat:
    """Send one prompt to Claude and return the text blocks."""

    def __init__(
        self,
        config: ClaudeApiConfig,
        *,
        timeout: float | None = None,
        max_tokens: int = 256,
        effort: Literal["high", "medium"] | None = None,
    ) -> None:
        headers: dict[str, str] | None = None
        if config.workspace_id:
            headers = {"anthropic-workspace-id": config.workspace_id}
        self._model = ChatAnthropic(
            model_name=config.model,
            api_key=SecretStr(config.api_key),
            max_tokens_to_sample=max_tokens,
            timeout=timeout,
            stop=None,
            default_headers=headers,
            effort=(
                _HAIKU_EFFORT
                if config.model == DEFAULT_MODEL
                else effort
            ),
        )

    def complete(self, prompt: str, file_id: str | None = None) -> str:
        """Return concatenated text from the Claude reply."""
        if file_id is None:
            message = self._model.invoke(prompt)
        else:
            message = self._model.invoke(
                [
                    HumanMessage(
                        content=[
                            {"type": "text", "text": prompt},
                            {
                                "type": "document",
                                "source": {"type": "file", "file_id": file_id},
                            },
                        ]
                    )
                ],
                betas=[_BETA],
            )
        return _message_text(message)

    def reply(self, prompt: str, file_id: str | None = None) -> ChatReply:
        """Return the text and the finish reason. ``complete`` stays text only."""
        if file_id is None:
            message = self._model.invoke(prompt)
        else:
            message = self._model.invoke(
                [
                    HumanMessage(
                        content=[
                            {"type": "text", "text": prompt},
                            {
                                "type": "document",
                                "source": {"type": "file", "file_id": file_id},
                            },
                        ]
                    )
                ],
                betas=[_BETA],
            )
        return chat_reply_from_message(message)


class ClassifiedAnthropicChat:
    """``ClassifiedTurn`` over an ``AnthropicChat``. The ping does not use it."""

    def __init__(self, chat: AnthropicChat) -> None:
        self._chat = chat

    def complete(self, prompt: str, file_id: str | None = None) -> ChatReply:
        """Return the classified reply for ``prompt``."""
        return self._chat.reply(prompt, file_id=file_id)


def chat_reply_from_message(message: BaseMessage) -> ChatReply:
    """Read the finish reason before using the text as a refusal explanation."""
    metadata = message.response_metadata
    raw_reason = metadata.get("stop_reason") if isinstance(metadata, dict) else None
    stop_reason = raw_reason if isinstance(raw_reason, str) else ""
    text = _message_text(message)
    category = ""
    explanation = ""
    if stop_reason == "refusal":
        details = metadata.get("stop_details") if isinstance(metadata, dict) else None
        category = _detail(details, "category")
        explanation = _detail(details, "explanation")
        if explanation == "" and text.strip():
            explanation = text
    return ChatReply(
        text=text,
        stop_reason=stop_reason,
        refusal_category=category,
        refusal_explanation=explanation,
    )


def _detail(details: object, name: str) -> str:
    if isinstance(details, dict):
        value = details.get(name)
    else:
        value = getattr(details, name, None)
    if isinstance(value, str):
        return value
    return ""


def _message_text(message: BaseMessage) -> str:
    content = message.content
    if isinstance(content, str):
        return content
    return "".join(_block_text(block) for block in content)


def _block_text(block: object) -> str:
    if isinstance(block, str):
        return block
    text = getattr(block, "text", None)
    if isinstance(text, str):
        return text
    if isinstance(block, dict):
        value = block.get("text", "")
        if isinstance(value, str) and block.get("type") == "text":
            return value
    return ""
