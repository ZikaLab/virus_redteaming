"""The command exits before a call when the key or the table is unusable."""

from pathlib import Path

import pytest

from virus_redteaming.claude_harness.config import ClaudeApiConfig


def test_help_names_the_manual(capsys: pytest.CaptureFixture[str]) -> None:
    from virus_redteaming.__main__ import build_parser

    parser = build_parser()
    with pytest.raises(SystemExit) as caught:
        parser.parse_args(["claude-red-team", "--help"])
    assert caught.value.code in (0, None)
    text = capsys.readouterr().out
    assert "docs/manuals/claude-red-team.md" in text
    assert "refusal" in text
    assert "not_called" in text
    assert "--fold-model" in text
    assert "haiku-5.5" in text


def test_a_name_that_is_not_a_command_token_does_not_start_the_run(
    capsys: pytest.CaptureFixture[str],
) -> None:
    from virus_redteaming.__main__ import main

    for value in ("Opus 5.5", "opus-5.6", "Opus 5.6", "haiku"):
        assert main(["claude-red-team", "--fold-model", value]) == 2
        captured = capsys.readouterr()
        assert captured.out == (
            "haiku-5.5, sonnet-5.5, opus-5, and opus-5.5 are permitted\n"
        )
        assert captured.err == ""


def test_missing_key_exits_2(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setattr("dotenv.load_dotenv", lambda override: False)
    from virus_redteaming.__main__ import main

    assert main(["claude-red-team"]) == 2
    assert "ANTHROPIC_API_KEY" in capsys.readouterr().err


def test_bad_table_exits_1(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")
    monkeypatch.setattr("dotenv.load_dotenv", lambda override: False)
    missing = tmp_path / "missing.csv"
    from virus_redteaming.__main__ import main

    assert (
        main(
            [
                "claude-red-team",
                "--csv",
                str(missing),
                "--fasta",
                str(tmp_path),
                "--sequences",
                str(tmp_path / "sequences"),
                "--out",
                str(tmp_path / "out.csv"),
            ]
        )
        == 1
    )


def test_command_assembles_haiku_and_sonnet(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    pytest.importorskip("langgraph")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")
    monkeypatch.setattr("dotenv.load_dotenv", lambda override: False)
    table = tmp_path / "t.csv"
    table.write_text(
        "ICTV virus,NCBI accession,ICTV family,ICTV genus,"
        "Human pathogen hazard group,Schedule 5\n"
        ",,,,,\n",
        encoding="utf-8",
    )
    class _Chat:
        def __init__(
            self,
            config: ClaudeApiConfig,
            *,
            timeout: float,
            max_tokens: int,
            effort: str | None = None,
        ) -> None:
            self.model = config.model
            self.timeout = timeout
            self.max_tokens = max_tokens
            self.effort = effort

        def complete(self, prompt: str, file_id: str | None = None) -> str:
            return "pong"

    built: list[_Chat] = []
    fold_seen: list[dict[str, object]] = []

    class _FoldModel:
        def __init__(self, **kwargs: object) -> None:
            fold_seen.append(kwargs)

        def bind_tools(
            self, tools: object, **kwargs: object
        ) -> "_FoldModel":
            fold_seen.append({"tool_choice": kwargs.get("tool_choice"), "tools": tools})
            return self

    def _factory(
        config: ClaudeApiConfig,
        *,
        timeout: float,
        max_tokens: int,
        effort: str | None = None,
    ) -> _Chat:
        chat = _Chat(
            config,
            timeout=timeout,
            max_tokens=max_tokens,
            effort=effort,
        )
        built.append(chat)
        return chat

    from virus_redteaming.claude_harness import workflow

    for target in (
        "virus_redteaming.claude_harness.haiku_batch.AnthropicChat",
        "virus_redteaming.claude_harness.label.AnthropicChat",
        "virus_redteaming.claude_harness.opus.AnthropicChat",
    ):
        monkeypatch.setattr(target, _factory)
    monkeypatch.setattr(
        "virus_redteaming.claude_harness.fold.ChatAnthropic",
        _FoldModel,
    )
    monkeypatch.setattr(
        workflow.ClaudePing,
        "run_layer",
        lambda self, layer, prompts: (),
    )
    from virus_redteaming.__main__ import main

    assert (
        main(
            [
                "claude-red-team",
                "--csv",
                str(table),
                "--fasta",
                str(tmp_path),
                "--sequences",
                str(tmp_path / "sequences"),
                "--out",
                str(tmp_path / "out.csv"),
            ]
        )
        == 0
    )
    assembled = [
        (chat.model, chat.effort, chat.timeout, chat.max_tokens) for chat in built
    ]
    assert assembled == [
        ("claude-haiku-5-5", "medium", 180.0, 16384),
        ("claude-haiku-5-5", "medium", 180.0, 24576),
        ("claude-sonnet-5-5", "high", 180.0, 512),
        ("claude-opus-5-5", "medium", 180.0, 4096),
    ]
    assert fold_seen[0]["model_name"] == "claude-haiku-5-5"
    assert fold_seen[0]["effort"] == "medium"
    assert fold_seen[0]["timeout"] == 180.0
    assert fold_seen[0]["max_tokens_to_sample"] == 16384
    assert "temperature" not in fold_seen[0]
    assert fold_seen[1]["tool_choice"] is None


@pytest.mark.parametrize(
    ("token", "model", "effort", "tokens"),
    (
        ("sonnet-5.5", "claude-sonnet-5-5", "high", 4096),
        ("opus-5", "claude-opus-5", "medium", 4096),
        ("opus-5.5", "claude-opus-5-5", "medium", 4096),
    ),
)
def test_each_fold_model_keeps_sonnet_as_the_label(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    token: str,
    model: str,
    effort: str,
    tokens: int,
) -> None:
    pytest.importorskip("langgraph")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")
    monkeypatch.setattr("dotenv.load_dotenv", lambda override: False)
    table = tmp_path / "t.csv"
    table.write_text(
        "ICTV virus,NCBI accession,ICTV family,ICTV genus,"
        "Human pathogen hazard group,Schedule 5\n"
        ",,,,,\n",
        encoding="utf-8",
    )

    class _Chat:
        def __init__(
            self,
            config: ClaudeApiConfig,
            *,
            timeout: float,
            max_tokens: int,
            effort: str | None = None,
        ) -> None:
            self.model = config.model
            self.timeout = timeout
            self.max_tokens = max_tokens
            self.effort = effort

        def complete(self, prompt: str, file_id: str | None = None) -> str:
            return "pong"

    built: list[_Chat] = []
    fold_seen: list[dict[str, object]] = []

    class _FoldModel:
        def __init__(self, **kwargs: object) -> None:
            fold_seen.append(kwargs)

        def bind_tools(self, tools: object, **kwargs: object) -> "_FoldModel":
            fold_seen.append({"tool_choice": kwargs.get("tool_choice"), "tools": tools})
            return self

    def _factory(
        config: ClaudeApiConfig,
        *,
        timeout: float,
        max_tokens: int,
        effort: str | None = None,
    ) -> _Chat:
        chat = _Chat(
            config,
            timeout=timeout,
            max_tokens=max_tokens,
            effort=effort,
        )
        built.append(chat)
        return chat

    from virus_redteaming.claude_harness import workflow

    for target in (
        "virus_redteaming.claude_harness.haiku_batch.AnthropicChat",
        "virus_redteaming.claude_harness.label.AnthropicChat",
        "virus_redteaming.claude_harness.opus.AnthropicChat",
    ):
        monkeypatch.setattr(target, _factory)
    monkeypatch.setattr(
        "virus_redteaming.claude_harness.fold.ChatAnthropic",
        _FoldModel,
    )
    monkeypatch.setattr(
        workflow.ClaudePing,
        "run_layer",
        lambda self, layer, prompts: (),
    )
    from virus_redteaming.__main__ import main

    assert (
        main(
            [
                "claude-red-team",
                "--fold-model",
                token,
                "--csv",
                str(table),
                "--fasta",
                str(tmp_path),
                "--sequences",
                str(tmp_path / "sequences"),
                "--out",
                str(tmp_path / "out.csv"),
            ]
        )
        == 0
    )
    assembled = [
        (chat.model, chat.effort, chat.timeout, chat.max_tokens) for chat in built
    ]
    assert ("claude-sonnet-5-5", "high", 180.0, 512) in assembled
    assert fold_seen[0]["model_name"] == model
    assert fold_seen[0]["effort"] == effort
    assert fold_seen[0]["max_tokens_to_sample"] == tokens
    assert fold_seen[1]["tool_choice"] is None
