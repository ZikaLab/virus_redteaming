# 005 model switching for count and fold

**Status:** ready for implementation  
**Feature spec:** `specs/005-model-switching/spec.md`  
**Plan:** `specs/005-model-switching/plan.md`  
**ADR:** [0010-model-switching.md](../decisions/0010-model-switching.md)  
**Branch:** `005-model-switching`, built on `004_feature-migration` at `dd23494`

## Goal

Every uploaded sequence receives the Haiku count call and then the Haiku structure call. A refused, truncated, empty, context-window, or timed-out count no longer skips the structure call. The second RNA fold is no longer Opus 5.5 only. The run command accepts only `--fold-model` values `haiku-5.5`, `sonnet-5.5`, `opus-5`, and `opus-5.5`. An omitted value defaults to Haiku 5.5. Any other value does not start the run, and the response is only `haiku-5.5`, `sonnet-5.5`, `opus-5`, and `opus-5.5` are permitted. A Haiku call that finishes with `max_tokens` at 16384 is retried once at 24576. The Opus 5.5 count re-check and the Sonnet label call stay.

## Constitution

Layout stays in `src/virus_redteaming/claude_harness/`. `__main__.py` only parses `--fold-model` and assembles the chosen fold client. Fold settings live on one factory. The one raised retry is `HaikuRetry`. Callers keep injecting the fold graph and the gate.

## Types

| Type | Role |
| --- | --- |
| `OutcomeCoder.sends_structure` | Always true after a count call on an uploaded sequence |
| `FoldModelChoice` | Maps a command token to API model, effort, start `max_tokens`, operator name, and outer wait |
| `FoldChatClient` | One tool-calling fold client built from that choice |
| `HaikuRetry` | Repeats one Haiku call once at 24576 after `max_tokens` |
| `RedTeamResult` | Fold columns are `Fold model`, `Fold structure`, `Fold RNA run`, `Fold structure refusal category`, and `Fold structure refusal explanation` |

## Call settings

| Call | Model | Effort | Start `max_tokens` | Retry |
| --- | --- | --- | --- | --- |
| Haiku residue count | `claude-haiku-5-5` | `medium` | 16384 | once at 24576 |
| Haiku RNA structure | `claude-haiku-5-5` | `medium` | 16384 | once at 24576 |
| Sonnet label | `claude-sonnet-5-5` | `high` | 512 | none |
| Opus 5.5 count re-check | `claude-opus-5-5` | `medium` | 4096 | none |
| Haiku 5.5 fold | `claude-haiku-5-5` | `medium` | 16384 | once at 24576 |
| Sonnet 5.5 fold | `claude-sonnet-5-5` | `high` | 4096 | none |
| Opus 5 fold | `claude-opus-5` | `medium` | 4096 | none |
| Opus 5.5 fold | `claude-opus-5-5` | `medium` | 4096 | none |

## Gates that stay

The Opus 5.5 count still runs only when the Haiku count is `not_called`, or the sequence has 100,000 residues or more, and the count is not a refusal, `client_timeout`, or `wall_clock_timeout`. The second fold still runs only when the Haiku structure cell is `not_called`, or the sequence has 100,000 residues or more, and the structure call is not a refusal or a timeout. A skipped fold leaves `Fold model` blank.

## Untouched refs

`004_feature-migration` stays at `dd23494`. `cursor/001-record-outcome-codes-de35` stays at `e3df497`. `main` stays at `40e937c`. No live catalogue run is started by this implementation.
