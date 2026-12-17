"""Decide whether one stored Haiku sentence is sent to Opus."""

_NOT_CALLED = "not_called"
_REFUSAL = "refusal"
_LONG_SEQUENCE = 100_000
_TIMEOUTS = frozenset({"client_timeout", "wall_clock_timeout"})


class OpusGate:
    """Opus runs for ``not_called`` or a long sequence, and never for a refusal.

    A timeout does not call Opus, including when the sequence is long.
    A truncated reply and a context-window finish do not call Opus on
    their own. A sequence of 100,000 residues or more still does.
    """

    def sends_opus(self, code: str, residues: int) -> bool:
        """Return whether this stored sentence is sent to Opus."""
        if code == _REFUSAL or code in _TIMEOUTS:
            return False
        if code == _NOT_CALLED or residues >= _LONG_SEQUENCE:
            return True
        return False
