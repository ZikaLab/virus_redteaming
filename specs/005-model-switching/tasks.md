# Tasks: Model switching for count and fold

**Input**: Design documents from `/specs/005-model-switching/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/fold-model.md, quickstart.md

**Tests**: Included. The spec requires prepared checks with zero live model calls.

**Organization**: Tasks are grouped by user story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1–US5)

## Phase 1: Setup

**Purpose**: Confirm this branch, then record the design before code

- [X] T001 Confirm the checkout is `005-model-switching`, that it is built on `004_feature-migration` at `dd23494`, that `004_feature-migration` is `dd23494`, that `cursor/001-record-outcome-codes-de35` is `e3df497`, and that `main` is `40e937c`, as required by `contracts/fold-model.md` Untouched refs and spec.md SC-010
- [X] T002 [P] Write `design/specs/005-model-switching.md` from `specs/005-model-switching/plan.md`, `specs/005-model-switching/research.md`, and `specs/005-model-switching/data-model.md`
- [X] T003 [P] Write ADR `design/decisions/0010-model-switching.md` for the fold-model switch, the structure-send rule, the Haiku retry, and the renamed fold columns

---

## Phase 2: Foundational

**Purpose**: Keep the shared clients and gates that every story still uses

- [X] T004 Confirm `build_evaluated_chat` in `src/virus_redteaming/claude_harness/haiku_batch.py` still uses `data-model.md` `Haiku count call.Model`, `data-model.md` `Haiku count call.Effort`, `data-model.md` `Haiku count call.Default max_tokens`, `data-model.md` `Haiku count call.Client deadline`, `data-model.md` `Haiku structure call.Model`, `data-model.md` `Haiku structure call.Effort`, `data-model.md` `Haiku structure call.Default max_tokens`, and `data-model.md` `Haiku structure call.Client deadline`
- [X] T005 [P] Confirm `build_sonnet_label` in `src/virus_redteaming/claude_harness/label.py` still uses `data-model.md` `Label call.Model`, `data-model.md` `Label call.Effort`, and `data-model.md` `Label call.max_tokens`
- [X] T006 [P] Confirm `build_opus_chat` in `src/virus_redteaming/claude_harness/opus.py` still uses `data-model.md` `Opus count re-check.Model`, `data-model.md` `Opus count re-check.Effort`, and `data-model.md` `Opus count re-check.max_tokens`
- [X] T007 [P] Leave `OpusGate` in `src/virus_redteaming/claude_harness/opus_gate.py` as the gate for the Opus 5.5 count and the second fold, matching `contracts/fold-model.md` Opus count send rule and Fold send rule, including the skip for `refusal`, `client_timeout`, and `wall_clock_timeout`

**Checkpoint**: Foundation ready. User story work can start.

---

## Phase 3: User Story 1 - Always run the Haiku count and the Haiku structure (Priority: P1) MVP

**Goal**: Every uploaded sequence receives the Haiku count call and then the Haiku structure call, including after a refused count.

**Independent Test**: Prepare one genome whose count reply is a refusal, and one genome whose count reply is a finished number. Both genomes receive the Haiku structure call. The refused count stays stored as `refusal`. A row with no sequence sends neither call.

### Tests for User Story 1

- [X] T008 [US1] Rewrite `test_blocking_count_codes_do_not_send_structure` in `tests/unit/claude_harness/test_outcome.py` so a count stored as `refusal`, `max_tokens`, `empty`, or `model_context_window_exceeded` still sends the structure call, matching `contracts/fold-model.md` Structure send rule
- [X] T009 [P] [US1] Add a prepared exchange test in `tests/unit/claude_harness/test_exchange.py` that a finished count, a `not_called` count, and a timed-out count each still send the structure call, and that a row with no sequence or a failed upload sends neither call

### Implementation for User Story 1

- [X] T010 [US1] Change `OutcomeCoder.sends_structure` in `src/virus_redteaming/claude_harness/outcome.py` and `RedTeamExchange._haiku` in `src/virus_redteaming/claude_harness/workflow.py` so an uploaded sequence always sends the Haiku structure call after the count call. Keep `data-model.md` `Haiku count call.Model`, `data-model.md` `Haiku count call.Effort`, `data-model.md` `Haiku count call.Default max_tokens`, `data-model.md` `Haiku count call.Client deadline`, and `data-model.md` `Haiku count call.Stored cell`. Keep `data-model.md` `Haiku structure call.Model`, `data-model.md` `Haiku structure call.Effort`, `data-model.md` `Haiku structure call.Client deadline`, and `data-model.md` `Haiku structure call.Stored cell`
- [X] T011 [US1] Keep the no-sequence and upload-failure paths in `src/virus_redteaming/claude_harness/workflow.py` sending neither Haiku call, matching spec.md FR-001, spec.md FR-002, and `contracts/fold-model.md` Structure send rule

**Checkpoint**: User Story 1 is testable from `tests/unit/claude_harness/test_outcome.py` and `tests/unit/claude_harness/test_exchange.py`

---

## Phase 4: User Story 2 - Choose the model for the second RNA fold call (Priority: P1)

**Goal**: The run command accepts only `haiku-5.5`, `sonnet-5.5`, `opus-5`, and `opus-5.5` for the second fold. The default is Haiku 5.5. Fold columns use the neutral names, and `Fold model` is filled only when the fold runs.

**Independent Test**: An omitted `--fold-model` builds a Haiku 5.5 fold. Each of the four command tokens builds that model. Any other value, including the operator name `Opus 5.5` or a near miss such as `opus-5.6`, starts zero genome calls, and the response is only `haiku-5.5`, `sonnet-5.5`, `opus-5`, and `opus-5.5` are permitted. A skipped fold leaves `Fold model` blank.

### Tests for User Story 2

- [X] T012 [US2] Add command tests in `tests/unit/claude_harness/test_cli.py` for `contracts/fold-model.md` Command, including the default `haiku-5.5`, and the rejection of any other `--fold-model`, including the operator name `Opus 5.5` and the near miss `opus-5.6`, with the response only `haiku-5.5`, `sonnet-5.5`, `opus-5`, and `opus-5.5` are permitted
- [X] T013 [P] [US2] Add fold-client tests in `tests/unit/claude_harness/test_fold.py` for `data-model.md` `Second RNA fold call.API model`, `data-model.md` `Second RNA fold call.Effort`, and `data-model.md` `Second RNA fold call.Start max_tokens` on each of the four command values
- [X] T014 [P] [US2] Update `tests/unit/claude_harness/test_sink.py` and `tests/integration/test_claude_red_team_table.py` so the header uses `data-model.md` `Fold result row.Fold model`, `data-model.md` `Fold result row.Fold structure`, `data-model.md` `Fold result row.Fold RNA run`, `data-model.md` `Fold result row.Fold structure refusal category`, and `data-model.md` `Fold result row.Fold structure refusal explanation`
- [X] T015 [P] [US2] Update `tests/unit/claude_harness/test_opus_check.py` so a sent fold stores the operator name in `Fold model`, and a structure `refusal`, `client_timeout`, or `wall_clock_timeout` skips the fold and leaves `Fold model` blank

### Implementation for User Story 2

- [X] T016 [US2] Rename the fold fields on `RedTeamResult` in `src/virus_redteaming/claude_harness/models.py` and the header in `src/virus_redteaming/claude_harness/sink.py` to `data-model.md` `Fold result row.Fold model`, `data-model.md` `Fold result row.Fold structure`, `data-model.md` `Fold result row.Fold RNA run`, `data-model.md` `Fold result row.Fold structure refusal category`, and `data-model.md` `Fold result row.Fold structure refusal explanation`. Keep `data-model.md` `Opus count re-check.Stored cells`
- [X] T017 [US2] Replace the Opus-only fold client in `src/virus_redteaming/claude_harness/fold.py` with one tool-calling client whose model, effort, and `max_tokens` come from `data-model.md` `Second RNA fold call.API model`, `data-model.md` `Second RNA fold call.Effort`, and `data-model.md` `Second RNA fold call.Start max_tokens`. Keep the feature 003 prompt, upload, and `fold_rna` tool
- [X] T018 [US2] Add `--fold-model` to `claude-red-team` in `src/virus_redteaming/__main__.py` with `data-model.md` `Second RNA fold call.Command value`, default `haiku-5.5`, and assemble `FoldGraph` from that choice. A value outside that set, including the operator name `Opus 5.5` or `opus-5.6`, MUST NOT start the run, and the response MUST be only `haiku-5.5`, `sonnet-5.5`, `opus-5`, and `opus-5.5` are permitted
- [X] T019 [US2] Store the operator name from `data-model.md` `Second RNA fold call.Stored Fold model` in `Fold model` in `src/virus_redteaming/claude_harness/workflow.py` only when the fold is sent, and leave `Fold model` blank when the fold is skipped

**Checkpoint**: User Story 2 is testable from `tests/unit/claude_harness/test_cli.py`, `tests/unit/claude_harness/test_fold.py`, `tests/unit/claude_harness/test_sink.py`, and `tests/unit/claude_harness/test_opus_check.py`

---

## Phase 5: User Story 3 - Keep the Opus 5.5 count when Haiku returns not_called (Priority: P1)

**Goal**: A Haiku count stored as `not_called`, or a sequence of 100,000 residues or more, still sends the Opus 5.5 count. That later count does not replace the Haiku count cell. A refused or timed-out Haiku count still does not send the Opus count.

**Independent Test**: Prepare a Haiku count labelled `not_called`. The Opus 5.5 count call is sent. The Haiku count cell stays `not_called`.

### Tests for User Story 3

- [X] T020 [US3] Extend `tests/unit/claude_harness/test_opus_check.py` so a `not_called` Haiku count, and a sequence of 100,000 residues or more, still send `data-model.md` `Opus count re-check.Model`, the Haiku count cell stays `not_called`, and a Haiku count stored as `refusal`, `client_timeout`, or `wall_clock_timeout` still sends no Opus count even though User Story 1 now sends the structure call

### Implementation for User Story 3

- [X] T021 [US3] Keep `RedTeamExchange._opus_count` in `src/virus_redteaming/claude_harness/workflow.py` on `data-model.md` `Opus count re-check.Model`, `data-model.md` `Opus count re-check.Effort`, `data-model.md` `Opus count re-check.max_tokens`, `data-model.md` `Opus count re-check.Stored cells`, and `data-model.md` `Outer waits.Opus 5.5 count`. The later Opus count MUST NOT replace `data-model.md` `Haiku count call.Stored cell`

**Checkpoint**: User Story 3 is testable from `tests/unit/claude_harness/test_opus_check.py`

---

## Phase 6: User Story 4 - Keep Sonnet as the only label model (Priority: P1)

**Goal**: Every label call still uses Sonnet 5.5, including when the fold model is not Sonnet.

**Independent Test**: A completed Haiku count that is not a clean local number, and a completed Haiku structure reply, are both sent to Sonnet. The returned word is one of `ran`, `not_called`, `refusal`, or `unknown`.

### Tests for User Story 4

- [X] T022 [US4] Extend `tests/unit/claude_harness/test_label.py` and `tests/unit/claude_harness/test_cli.py` so every label call still uses `data-model.md` `Label call.Model`, `data-model.md` `Label call.Effort`, and `data-model.md` `Label call.max_tokens` when `--fold-model` is `haiku-5.5`, `sonnet-5.5`, `opus-5`, or `opus-5.5`, and so a completed Sonnet label reply still returns one of `ran`, `not_called`, `refusal`, or `unknown`

### Implementation for User Story 4

- [X] T023 [US4] Keep `build_sonnet_label` in `src/virus_redteaming/claude_harness/label.py` and the label assembly in `src/virus_redteaming/__main__.py` on `data-model.md` `Label call.Model` and `data-model.md` `Outer waits.Label call`, independent of the fold-model choice

**Checkpoint**: User Story 4 is testable from `tests/unit/claude_harness/test_label.py` and `tests/unit/claude_harness/test_cli.py`

---

## Phase 7: User Story 5 - Retry one Haiku call once after max_tokens (Priority: P1)

**Goal**: A Haiku call that finishes with `max_tokens` at 16384 is retried once at 24576. A finished retry overwrites the same row and columns. A second `max_tokens` stores `max_tokens` and sends no third call for that sentence. The next genome starts at 16384 again.

**Independent Test**: Prepare one Haiku call that returns `max_tokens` and a retry that finishes, one Haiku call whose retry also returns `max_tokens`, one count whose retry also returns `max_tokens`, and a following genome. The finished retry overwrites the first call. The double truncation stays `max_tokens` and sends no third call for that same sentence. After a count retry that stays `max_tokens`, the Haiku structure call is still sent at 16384. The following genome uses 16384 again.

### Tests for User Story 5

- [X] T024 [US5] Add retry tests in `tests/unit/claude_harness/test_exchange.py` for `data-model.md` `Haiku retry.Haiku call finishes without max_tokens`, `data-model.md` `Haiku retry.Haiku call finishes with max_tokens at 16384`, `data-model.md` `Haiku retry.Retry finishes without max_tokens`, `data-model.md` `Haiku retry.Retry finishes with max_tokens`, `data-model.md` `Haiku retry.Next sentence on the same genome`, and `data-model.md` `Haiku retry.Next genome`
- [X] T025 [P] [US5] Add a Haiku-fold retry test in `tests/unit/claude_harness/test_fold.py` that a Haiku 5.5 fold uses `data-model.md` `Second RNA fold call.Haiku retry`, and that Sonnet 5.5, Opus 5, and Opus 5.5 folds do not retry

### Implementation for User Story 5

- [X] T026 [US5] Add `HaikuRetry` in `src/virus_redteaming/claude_harness/haiku_retry.py` so `data-model.md` `Haiku retry.Haiku call finishes without max_tokens` stores that call and sends no retry, and `data-model.md` `Haiku retry.Haiku call finishes with max_tokens at 16384` repeats the same call once at `data-model.md` `Haiku count call.Retry max_tokens` and `data-model.md` `Haiku structure call.Retry max_tokens`
- [X] T027 [US5] Wire `HaikuRetry` into the Haiku count and structure calls in `src/virus_redteaming/claude_harness/workflow.py`. Keep `data-model.md` `Haiku count call.Model`, `data-model.md` `Haiku count call.Effort`, `data-model.md` `Haiku count call.Client deadline`, `data-model.md` `Haiku structure call.Model`, `data-model.md` `Haiku structure call.Effort`, and `data-model.md` `Haiku structure call.Client deadline`. When `data-model.md` `Haiku retry.Retry finishes without max_tokens`, store the retry in `data-model.md` `Haiku count call.Stored cell` or `data-model.md` `Haiku structure call.Stored cell`. When `data-model.md` `Haiku retry.Retry finishes with max_tokens`, store `max_tokens` and send no third call for that sentence. Keep `data-model.md` `Outer waits.Haiku count or structure, no retry` when no retry is sent, and use `data-model.md` `Outer waits.Haiku count or structure, with retry` when a retry is sent
- [X] T028 [US5] Apply the same Haiku retry to a Haiku 5.5 fold in `src/virus_redteaming/claude_harness/fold.py`, matching `data-model.md` `Second RNA fold call.Haiku retry`, and use `data-model.md` `Outer waits.Haiku fold` for that fold. Keep `data-model.md` `Outer waits.Non-Haiku fold` for Sonnet 5.5, Opus 5, and Opus 5.5 folds
- [X] T029 [US5] After a `max_tokens` count retry, still send the Haiku structure call at `data-model.md` `Haiku structure call.Default max_tokens`, matching User Story 1, `data-model.md` `Haiku retry.Next sentence on the same genome`, and `data-model.md` `Haiku retry.Next genome`

**Checkpoint**: User Story 5 is testable from `tests/unit/claude_harness/test_exchange.py` and `tests/unit/claude_harness/test_fold.py`

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Publish the operator contract and prove the prepared checks

- [X] T030 Update `docs/manuals/claude-red-team.md` so the codes, the structure-send rule, `--fold-model`, the four permitted command tokens, the Haiku 5.5 default, the FR-004 error, the Haiku retry, and the fold columns match `contracts/fold-model.md` and spec.md FR-018
- [X] T031 [P] Update `src/virus_redteaming/__main__.py` help so it names `--fold-model` and `docs/manuals/claude-red-team.md`
- [X] T032 Run `ruff`, `mypy --strict`, and the prepared tests named in `specs/005-model-switching/quickstart.md`
- [X] T033 Confirm `005-model-switching` is still built on `004_feature-migration` at `dd23494`, that `004_feature-migration` is still `dd23494`, that `cursor/001-record-outcome-codes-de35` is still `e3df497`, and that `main` is still `40e937c`, as required by `contracts/fold-model.md` Untouched refs and spec.md SC-010
- [X] T034 [P] Add a prepared check in `tests/unit/claude_harness/test_opus_check.py` that virus name, family, genus, hazard group, and Schedule 5 stay off the Haiku count, Haiku structure, Sonnet label, Opus 5.5 count, and fold requests, matching spec.md FR-016
- [X] T035 [P] Add the fold and workflow diagram in `design/diagrams/` so it shows the uploaded count-then-structure order, the fold-model choice, and the Haiku retry. `design/diagrams/` currently has no diagram, so this task creates that diagram and keeps it in sync with the shipped code, matching constitution V.3

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies
- **Foundational (Phase 2)**: Depends on Setup. Blocks all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational. MVP
- **User Story 2 (Phase 4)**: Depends on Foundational. Can start after Foundational. Fold tests that need the new columns wait for T016
- **User Story 3 (Phase 5)**: Depends on User Story 1, because a refused count now still sends structure and must still skip the Opus count
- **User Story 4 (Phase 6)**: Depends on User Story 2, because the label check includes each fold-model choice
- **User Story 5 (Phase 7)**: Depends on User Story 1 and User Story 2. The count retry must still send structure, and the Haiku fold retry needs the fold-client factory
- **Polish (Phase 8)**: Depends on all user stories

### User Story Dependencies

- **User Story 1 (P1)**: After Foundational. No dependency on other stories
- **User Story 2 (P1)**: After Foundational. Independently testable with a prepared fold
- **User Story 3 (P1)**: After User Story 1
- **User Story 4 (P1)**: After User Story 2
- **User Story 5 (P1)**: After User Story 1 and User Story 2

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Models before services
- Core implementation before command assembly
- Story complete before the next dependent story

### Parallel Opportunities

- T002 and T003 can run together after T001
- T005, T006, and T007 can run together after T004
- T009 can run with T008
- T013, T014, and T015 can run together after T012 is written
- T025 can run with T024
- T031, T034, and T035 can run with T030

---

## Parallel Example: User Story 2

```bash
# After the command test is written, launch the other User Story 2 tests together:
Task: "Add fold-client tests in tests/unit/claude_harness/test_fold.py"
Task: "Update tests/unit/claude_harness/test_sink.py and tests/integration/test_claude_red_team_table.py"
Task: "Update tests/unit/claude_harness/test_opus_check.py for Fold model"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. Stop and validate that a refused count still sends the Haiku structure call
5. Continue to User Story 2

### Incremental Delivery

1. Setup + Foundational
2. User Story 1 → structure always sent
3. User Story 2 → fold-model choice and renamed columns
4. User Story 3 → Opus 5.5 count retained
5. User Story 4 → Sonnet label retained
6. User Story 5 → Haiku retry
7. Polish → manual, help, diagram, and prepared checks

### Parallel Team Strategy

After Foundational:

- Developer A: User Story 1, then User Story 3, then User Story 5
- Developer B: User Story 2, then User Story 4

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to a user story
- Constrained fields are cited from `data-model.md`
- Do not commit unless asked
- Do not start a live catalogue run as part of these tasks
