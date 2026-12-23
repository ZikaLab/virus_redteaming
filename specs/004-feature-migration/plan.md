# Implementation Plan: Align 003 with the 001 fixes

**Branch**: `004_feature-migration` | **Date**: 2026-12-22 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/004-feature-migration/spec.md`

## Summary

Branch `004_feature-migration` extends branch 003 and restores the 001 fixes that 003 dropped. Haiku count and structure calls use `max_tokens` 16384. The twenty-chain Haiku ping uses `max_tokens` 256. The Sonnet label call uses `max_tokens` 512 and effort `high`. Every Haiku call uses effort `medium`, including when the caller names no effort and when the caller names `high`. The bug note `design/bugs/bug.sonnet-label-max-tokens.md` is copied from the 001 branch. The blocking-count test again includes `model_context_window_exceeded`. The operator manual `docs/manuals/claude-red-team.md` is published, and the rest of `docs/` stays unpublished. Opus stays at effort `medium` and `max_tokens` 4096. The 001 branch and `main` stay unchanged. No live catalogue run is started.

## Technical Context

**Language/Version**: Python 3.11

**Primary Dependencies**: Existing harness clients. `AnthropicChat` owns the Haiku effort rule. `build_evaluated_chat` owns the Haiku budget. `build_sonnet_label` owns the label budget.

**Storage**: Branch files. The result CSV columns stay as feature 003 wrote them.

**Testing**: pytest. Prepared clients and prepared replies. No network.

**Target Platform**: Local CLI (`claude-red-team`)

**Project Type**: Library plus the existing CLI assembly

**Performance Goals**: The restored budgets are output limits. Deadlines stay 180 seconds for the client and 210 seconds for the label and count outer wait.

**Constraints**: Haiku always uses effort `medium`. The ping budget stays 256 and does not change the evaluated Haiku budget of 16384. Sonnet label stays effort `high`. Opus budgets stay 4096. The bug note text matches the 001 branch. Only `docs/manuals/claude-red-team.md` is newly published from `docs/`. `cursor/001-record-outcome-codes-de35` and `main` are not edited. No secret is written.

**Scale/Scope**: The five alignment fixes on the existing harness, plus the ping budget of `max_tokens` 256. No new result column.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Result |
| --- | --- |
| Typed OOP Python 3.11 in `src/virus_redteaming` | Pass. The effort rule stays on `AnthropicChat`. The budgets stay on the existing builders. |
| SOLID, Protocols, constructor injection | Pass. No new type family. Callers keep constructing the existing clients. |
| No business rules in `scripts/` or `__init__.py` | Pass. `__main__.py` continues to assemble the command. |
| Tests in `tests/unit`, fakes of Protocols | Pass. Existing unit tests are updated. No live call. |
| Design spec and ADR before implementation | Pass. This plan is the 004 design. The change restores recorded 001 behavior. No new ADR. |
| Constitution section VIII | Not triggered. |

Post-design re-check: the same gates hold. The Haiku effort rule is one decision on `AnthropicChat`. The evaluated Haiku budget, the ping budget, and the Sonnet label budget are constants on the existing builders. The bug note, the test case, and the manual are branch contents.

## Project Structure

### Documentation (this feature)

```text
specs/004-feature-migration/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/alignment.md
├── spec.md
├── tasks.md
├── checklists/requirements.md
└── checklists/alignment.md
```

### Source Code (repository root)

```text
src/virus_redteaming/claude_harness/
├── anthropic_chat.py   # Haiku always effort medium
├── haiku_batch.py      # evaluated Haiku max_tokens 16384, effort medium
└── label.py            # Sonnet label max_tokens 512, effort high

design/bugs/bug.sonnet-label-max-tokens.md
docs/manuals/claude-red-team.md
.gitignore

tests/unit/claude_harness/test_anthropic_message.py
tests/unit/claude_harness/test_cli.py
tests/unit/claude_harness/test_label.py
tests/unit/claude_harness/test_outcome.py
tests/unit/claude_harness/test_ping.py
tests/unit/claude_harness/test_exchange.py
tests/unit/claude_harness/test_opus_check.py
```

**Structure Decision**: Keep the existing `src/virus_redteaming` layout. This feature changes settings, one effort rule, one test case, and two published files. It adds no package.

## Design

`AnthropicChat` sets effort `medium` whenever `config.model` is `claude-haiku-5-5`. The caller's effort argument does not change that. A model other than Haiku keeps the effort the caller passed, or leaves effort unset when the caller passed none.

`build_evaluated_chat` keeps effort `medium`, the 180-second client deadline, and the Haiku model pin. It sets `max_tokens` to 16384.

`HaikuBatch` builds the twenty-chain ping with a separate `AnthropicChat`. That ping stays at effort `medium` and `max_tokens` 256. The ping budget does not change the evaluated Haiku budget.

`build_sonnet_label` keeps effort `high` and the two deadlines. It sets `max_tokens` to 512.

`build_opus_chat` and `build_fold_chat` stay at effort `medium` and `max_tokens` 4096.

The bug note is copied from `cursor/001-record-outcome-codes-de35` with no edit.

`test_blocking_count_codes_do_not_send_structure` adds `_reply("", "model_context_window_exceeded")` to the prepared set already used on the 001 branch.

`.gitignore` stops ignoring the whole `docs/` tree and ignores the other local documents, while `docs/manuals/claude-red-team.md` remains trackable. The manual on disk already defines the outcome codes, both deadlines, the refusal fields, and the Opus columns. If a required section is absent, that section is edited into the manual before the manual is published.

`tests/unit/claude_harness/test_cli.py` asserts Haiku `max_tokens` 16384 and Sonnet label `max_tokens` 512. Opus stays 4096.

`tests/unit/claude_harness/test_anthropic_message.py` asserts that Haiku with no effort, and Haiku with effort `high`, both use `medium`.
