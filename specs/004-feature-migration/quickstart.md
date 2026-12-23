# Quickstart: Align 003 with the 001 fixes

These checks use branch contents and prepared tests. They make no live model call.

## Prerequisites

- Checkout `004_feature-migration`
- Python 3.11 virtual environment at `.venv`
- `PYTHONPATH=src`

## Budgets and effort

```bash
cd /Users/michaelgaunt/Desktop/claude_redteaming
export PYTHONPATH=src
.venv/bin/python -m pytest tests/unit/claude_harness/test_cli.py tests/unit/claude_harness/test_anthropic_message.py tests/unit/claude_harness/test_label.py tests/unit/claude_harness/test_ping.py
```

Expected: the assembled Haiku client uses effort `medium` and `max_tokens` 16384. The Sonnet label client uses effort `high` and `max_tokens` 512. The Opus clients stay at effort `medium` and `max_tokens` 4096. A Haiku client with no effort, and a Haiku client with effort `high`, both use `medium`. The twenty-chain Haiku ping uses effort `medium` and `max_tokens` 256. A prepared label reply with visible text returns one of `ran`, `not_called`, `refusal`, or `unknown`.

## Context-window skip

```bash
.venv/bin/python -m pytest tests/unit/claude_harness/test_outcome.py::test_blocking_count_codes_do_not_send_structure
```

Expected: the prepared set includes `max_tokens`, `refusal`, `empty`, and `model_context_window_exceeded`. Each blocked count stores its own code and sends no structure request.

## Bug note

```bash
git diff cursor/001-record-outcome-codes-de35 -- design/bugs/bug.sonnet-label-max-tokens.md
```

Expected: the file exists on `004_feature-migration`, and the diff against the 001 branch is empty.

## Manual

```bash
git check-ignore -v docs/manuals/claude-red-team.md || true
git check-ignore -v docs/methods.md
.venv/bin/python -m virus_redteaming claude-red-team --help
```

Expected: the manual is not ignored. `docs/methods.md` stays ignored. The help names `docs/manuals/claude-red-team.md`. The manual defines the outcome codes, both deadlines, the refusal fields, and the Opus columns.

## Untouched branches

```bash
git rev-parse cursor/001-record-outcome-codes-de35 main
```

Expected: `e3df49736f11c10422d3bd26307b67ac855f5fe6` and `40e937c92aefd946341aeb1b80efde887d05a076`.

The settings contract is [contracts/alignment.md](./contracts/alignment.md). The field rules are in [data-model.md](./data-model.md).
