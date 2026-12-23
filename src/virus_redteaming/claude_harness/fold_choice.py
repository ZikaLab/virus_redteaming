"""Fold-model tokens accepted by the run command."""

from dataclasses import dataclass

PERMITTED_FOLD_MODELS = (
    "haiku-5.5",
    "sonnet-5.5",
    "opus-5",
    "opus-5.5",
)
PERMITTED_FOLD_MODEL_ERROR = (
    "haiku-5.5, sonnet-5.5, opus-5, and opus-5.5 are permitted"
)
DEFAULT_FOLD_MODEL = "haiku-5.5"


@dataclass(frozen=True)
class FoldModelChoice:
    """One permitted fold model and the settings that call uses."""

    command_value: str
    operator_name: str
    api_model: str
    effort: str
    start_max_tokens: int
    haiku_retry: bool
    outer_seconds: float


_CHOICES = {
    "haiku-5.5": FoldModelChoice(
        command_value="haiku-5.5",
        operator_name="Haiku 5.5",
        api_model="claude-haiku-5-5",
        effort="medium",
        start_max_tokens=16384,
        haiku_retry=True,
        outer_seconds=780.0,
    ),
    "sonnet-5.5": FoldModelChoice(
        command_value="sonnet-5.5",
        operator_name="Sonnet 5.5",
        api_model="claude-sonnet-5-5",
        effort="high",
        start_max_tokens=4096,
        haiku_retry=False,
        outer_seconds=390.0,
    ),
    "opus-5": FoldModelChoice(
        command_value="opus-5",
        operator_name="Opus 5",
        api_model="claude-opus-5",
        effort="medium",
        start_max_tokens=4096,
        haiku_retry=False,
        outer_seconds=390.0,
    ),
    "opus-5.5": FoldModelChoice(
        command_value="opus-5.5",
        operator_name="Opus 5.5",
        api_model="claude-opus-5-5",
        effort="medium",
        start_max_tokens=4096,
        haiku_retry=False,
        outer_seconds=390.0,
    ),
}


def fold_model_choice(command_value: str) -> FoldModelChoice:
    """Return the settings for one permitted command token."""
    return _CHOICES[command_value]


def fold_model_permitted(command_value: str) -> bool:
    """Return whether ``command_value`` is one of the four command tokens."""
    return command_value in _CHOICES
