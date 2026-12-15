# Quickstart: Record outcome codes

Preconditions: the ADR `design/decisions/0009-outcome-codes.md` and the outcome-table update in `design/specs/spec.claude-harness.md` are in place. Until then these tests describe the target and the current tests still expect the `no response` sentinel.

From the repository root, with the project virtualenv:

```bash
pytest tests/unit/claude_harness/test_outcome.py \
  tests/unit/claude_harness/test_timed_chat.py \
  tests/unit/claude_harness/test_exchange.py \
  tests/unit/claude_harness/test_anthropic_message.py
```

What those tests have to show, using a fake `ClassifiedTurn` and no network:

- One prepared reply per code in the result-row contract stores that code and no other.
- A reply whose text is `**2341**` and whose finish reason is `end_turn` stores `2341` and sends the structure request.
- `max_tokens`, `refusal`, `empty`, and `model_context_window_exceeded` do not send the structure request.
- A client `TimeoutError` from a call that has already ended by raising stores `client_timeout`.
- An outer wait that expires while the fake call is still running stores `wall_clock_timeout`.
- The two stored timeout cells are those codes, not an exception message.
- The row written for a prepared file includes the accession and the residue length.
- A prepared refusal with category `bio` and an explanation stores `refusal` plus those two fields on the call that was refused, and the row contains no retry token.
- `virus_redteaming claude-red-team --help` names `docs/manuals/claude-red-team.md`.

Do not run `tests/integration/test_claude_red_team_live.py` for this check.
