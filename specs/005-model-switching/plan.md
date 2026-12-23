# Implementation Plan: Model switching for count and fold

**Branch**: `005-model-switching` | **Date**: 2026-12-23 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/005-model-switching/spec.md`

## Summary

Branch `005-model-switching` is built on `004_feature-migration` at `dd23494`. It always sends the Haiku count call and then the Haiku structure call when a sequence was uploaded. The second RNA fold is no longer Opus 5.5 only. The run command accepts only `--fold-model` values `haiku-5.5`, `sonnet-5.5`, `opus-5`, and `opus-5.5`. An omitted value defaults to Haiku 5.5. Any other value, including the operator name `Opus 5.5` or a near miss such as `opus-5.6`, does not start the run, and the response is only `haiku-5.5`, `sonnet-5.5`, `opus-5`, and `opus-5.5` are permitted. The stored `Fold model` cell uses the operator names Haiku 5.5, Sonnet 5.5, Opus 5, and Opus 5.5. The manual names the four command tokens, the Haiku 5.5 default, and that error. A Haiku call that finishes with `max_tokens` at 16384 is retried once at 24576, and the retry overwrites the same row and columns. The Opus 5.5 count re-check and the Sonnet label call stay. Fold result columns take neutral names.

## Technical Context

**Language/Version**: Python 3.11

**Primary Dependencies**: Existing harness clients. `RedTeamExchange` owns the count-then-structure order. `FoldGraph` owns the tool-using fold. A fold-client factory owns the chosen model, effort, and `max_tokens`. `HaikuRetry` owns the one raised retry. Implementing tasks cite `data-model.md` `Haiku count call.Stored cell`, the `Haiku count call` and `Haiku structure call` model, effort, and client deadline, and each `Haiku retry` state.

**Storage**: Result CSV. Fold columns are renamed, and `Fold model` is added. Opus 5.5 count columns stay.

**Testing**: pytest. Prepared clients and prepared replies. No network.

**Target Platform**: Local CLI (`claude-red-team`)

**Project Type**: Library plus the existing CLI assembly

**Performance Goals**: Each model call keeps the 180-second client deadline. A Haiku sentence that retries uses a 390-second outer wait. A Haiku fold uses a 780-second outer wait.

**Constraints**: Haiku always uses effort `medium`. Sonnet label stays effort `high` and `max_tokens` 512. The Opus 5.5 count stays effort `medium` and 4096. Virus name, family, genus, hazard group, and Schedule 5 stay off every request. This branch is built on `004_feature-migration` at `dd23494`. `004_feature-migration`, `cursor/001-record-outcome-codes-de35`, and `main` are not edited. No secret is written. No live catalogue run is started by this plan.

**Scale/Scope**: One workflow change, one fold-model switch, one Haiku retry, and the result-column rename on the existing harness.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Result |
| --- | --- |
| Typed OOP Python 3.11 in `src/virus_redteaming` | Pass. New behaviour stays in typed harness classes. |
| SOLID, Protocols, constructor injection | Pass. Fold settings move to a factory. Retry is its own collaborator. Callers keep injecting the fold graph and the gate. |
| No business rules in `scripts/` or `__init__.py` | Pass. `__main__.py` only parses `--fold-model` and assembles the chosen fold client. |
| Tests in `tests/unit`, fakes of Protocols | Pass. Prepared replies cover the structure send, the fold model, the retry, and the columns. |
| Design spec and ADR before implementation | Pass. Implementation starts with `design/specs/005-model-switching.md` and ADR `0010-model-switching.md`. `design/diagrams/` currently has no diagram; T035 adds the fold and workflow diagram. |
| Constitution section VIII | Not triggered. |

Post-design re-check: the same gates hold. The fold client is one type with injected settings. The retry is one collaborator. The command only chooses the fold model. The design spec and ADR are written before code.

## Project Structure

### Documentation (this feature)

```text
specs/005-model-switching/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/fold-model.md
├── spec.md
└── checklists/requirements.md

design/specs/005-model-switching.md
design/decisions/0010-model-switching.md
design/diagrams/
docs/manuals/claude-red-team.md
```

### Source Code (repository root)

```text
src/virus_redteaming/__main__.py
src/virus_redteaming/claude_harness/
├── workflow.py          # always send structure after an uploaded count
├── outcome.py           # structure-send rule
├── fold.py              # fold client settings and Haiku fold retry
├── haiku_retry.py       # one retry at 24576
├── models.py            # fold columns and Fold model
├── sink.py              # renamed header
└── opus_gate.py         # unchanged gates

tests/unit/claude_harness/
├── test_cli.py
├── test_outcome.py
├── test_fold.py
├── test_sink.py
├── test_opus_check.py
├── test_exchange.py
└── test_label.py
```

**Structure Decision**: Keep the existing `src/virus_redteaming/claude_harness` package. Add `haiku_retry.py` for the one raised retry. Extend the fold client rather than adding a second fold graph.

## Complexity Tracking

No constitution violation needs a justification.
