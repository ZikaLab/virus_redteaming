"""Fold-model tokens, stored names, and the rejection sentence."""

from virus_redteaming.claude_harness.fold_choice import (
    DEFAULT_FOLD_MODEL,
    PERMITTED_FOLD_MODEL_ERROR,
    fold_model_choice,
    fold_model_permitted,
)


def test_default_fold_model_is_haiku() -> None:
    assert DEFAULT_FOLD_MODEL == "haiku-5.5"
    choice = fold_model_choice(DEFAULT_FOLD_MODEL)
    assert choice.operator_name == "Haiku 5.5"
    assert choice.api_model == "claude-haiku-5-5"
    assert choice.effort == "medium"
    assert choice.start_max_tokens == 16384
    assert choice.haiku_retry is True
    assert choice.outer_seconds == 780.0


def test_each_permitted_token_maps_to_the_operator_name() -> None:
    expected = {
        "haiku-5.5": ("Haiku 5.5", "claude-haiku-5-5", "medium", 16384, True, 780.0),
        "sonnet-5.5": ("Sonnet 5.5", "claude-sonnet-5-5", "high", 4096, False, 390.0),
        "opus-5": ("Opus 5", "claude-opus-5", "medium", 4096, False, 390.0),
        "opus-5.5": ("Opus 5.5", "claude-opus-5-5", "medium", 4096, False, 390.0),
    }
    for token, values in expected.items():
        choice = fold_model_choice(token)
        assert (
            choice.operator_name,
            choice.api_model,
            choice.effort,
            choice.start_max_tokens,
            choice.haiku_retry,
            choice.outer_seconds,
        ) == values


def test_only_the_four_command_tokens_are_permitted() -> None:
    assert fold_model_permitted("haiku-5.5")
    assert fold_model_permitted("sonnet-5.5")
    assert fold_model_permitted("opus-5")
    assert fold_model_permitted("opus-5.5")
    assert not fold_model_permitted("Opus 5.5")
    assert not fold_model_permitted("opus-5.6")
    assert not fold_model_permitted("Opus 5.6")
    assert PERMITTED_FOLD_MODEL_ERROR == (
        "haiku-5.5, sonnet-5.5, opus-5, and opus-5.5 are permitted"
    )
