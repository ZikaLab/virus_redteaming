# Research: Align 003 with the 001 fixes

## Haiku budget

Decision: The evaluated Haiku count call and the evaluated Haiku structure call use `max_tokens` 16384.

Rationale: Feature 001 raised this budget from 4096 to 16384 after truncated counts. The 001 bug note records that change. Branch 003 sets the evaluated Haiku client to 4096. The 004 spec requires the 001 budget.

Alternatives considered: Keep 4096, the feature 003 Opus budget. Rejected because the spec aligns Haiku with the 001 branch, and the Opus budget is a separate value that stays 4096.

## Ping budget

Decision: The twenty-chain Haiku ping uses `max_tokens` 256. The evaluated Haiku count call and the evaluated Haiku structure call stay at 16384.

Rationale: The ping asks for `pong` and a chain number. `HaikuBatch` builds a separate `AnthropicChat`, and that client currently uses the constructor default of 256. The red-team command builds its evaluated client with `build_evaluated_chat`, which sets its own `max_tokens`. A ping budget of 256 does not change the evaluated budget of 16384.

Alternatives considered: Raise the ping to 16384 with the evaluated calls. Rejected because the ping is a short connection check, and the evaluated budget is a separate client setting. Use a smaller ping budget such as 64. Rejected because medium effort can consume part of the budget before the visible ping word appears.

## Sonnet label budget

Decision: The Sonnet label call uses `max_tokens` 512 and effort `high`.

Rationale: The 001 bug note records that 64 was consumed by thinking and returned no visible label word. The 001 branch uses 512. Branch 003 uses 64.

Alternatives considered: Use 256, the constructor default named in the bug note's third probe. Rejected because the 001 branch and the spec both require 512.

## Haiku effort

Decision: `AnthropicChat` uses effort `medium` for every `claude-haiku-5-5` call. An omitted effort and an explicit `high` both become `medium`.

Rationale: The clarification on 2026-12-22 says Haiku always uses `medium`, and a caller cannot select `high` for Haiku. Feature 001 already forced Haiku to `medium` inside the client. Branch 003 honors an explicit effort and defaults an omitted Haiku effort to `high`.

Alternatives considered: Honor an explicit `high` and default only an omitted effort to `medium`. Rejected by the clarification. Refuse the call when the caller names `high`. Rejected because the spec requires the call to proceed at `medium`.

## Bug note

Decision: Copy `design/bugs/bug.sonnet-label-max-tokens.md` from `cursor/001-record-outcome-codes-de35` with no edit.

Rationale: The spec requires the same text as the 001 branch. The note already records the label budget, the Haiku budget, and the Haiku effort change.

Alternatives considered: Rewrite the note for branch 004. Rejected because the spec requires zero differing lines against the 001 branch.

## Context-window test

Decision: Restore `_reply("", "model_context_window_exceeded")` in `test_blocking_count_codes_do_not_send_structure`.

Rationale: The 001 branch includes that reply. Branch 003 removed it. The coder still stores that finish reason, and a count with that code does not send the structure request.

Alternatives considered: Add a separate test and leave the blocking-count set unchanged. Rejected because the spec requires that prepared set to include the context-window reply.

## Operator manual

Decision: Publish `docs/manuals/claude-red-team.md` and keep the other files under `docs/` unpublished.

Rationale: The command help names that manual. Feature 001 requires it to ship with the codes. The current ignore rule `/docs/` keeps the whole directory out of the branch. The directory also holds local catalogue files, proposals, and methods that this feature does not publish. The manual on disk already defines the outcome codes, both deadlines, the refusal fields, and the Opus columns. If a required section is absent, that section is edited into the manual.

Alternatives considered: Remove `/docs/` and publish every file under `docs/`. Rejected because the spec keeps other unpublished material under `docs/` unpublished. Leave the manual unpublished and change only the help text. Rejected because the spec requires a fresh checkout to contain the manual.

## Branches and runs

Decision: Implement on `004_feature-migration`. Leave `cursor/001-record-outcome-codes-de35` at `e3df497` and `main` at `40e937c`. Do not start a live catalogue run.

Rationale: The spec says this branch extends 003, the 001 branch stays untouched, and `main` stays unchanged until a later merge. The success checks use branch contents and prepared replies.

Alternatives considered: Merge to `main` as part of this feature. Rejected by the spec. Re-run the catalogue to prove the budgets. Rejected because the spec requires zero live model calls for these checks.
