# Tasks: Align 003 with the 001 fixes

**Input**: Design documents from `/specs/004-feature-migration/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/alignment.md, quickstart.md

**Tests**: Included. The spec requires prepared checks with zero live model calls.

**Organization**: Tasks are grouped by user story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1–US5)

## Phase 1: Setup

**Purpose**: Confirm this branch and the refs that stay unchanged

- [X] T001 Confirm the checkout is `004_feature-migration`, `cursor/001-record-outcome-codes-de35` is `e3df497`, and `main` is `40e937c`, as required by `contracts/alignment.md` Untouched refs
- [X] T002 Confirm `src/virus_redteaming/claude_harness/haiku_batch.py` still builds the evaluated Haiku client, `src/virus_redteaming/claude_harness/label.py` still builds the Sonnet label client, and `src/virus_redteaming/claude_harness/opus.py` plus `src/virus_redteaming/claude_harness/fold.py` still hold the Opus settings

---

## Phase 2: Foundational

**Purpose**: Keep the Opus budgets unchanged while the Haiku and Sonnet budgets are restored

- [X] T003 Leave `build_opus_chat` in `src/virus_redteaming/claude_harness/opus.py` and `build_fold_chat` in `src/virus_redteaming/claude_harness/fold.py` at `data-model.md` `Opus budget.Model`, `data-model.md` `Opus budget.max_tokens`, and `data-model.md` `Opus budget.Effort`

**Checkpoint**: Opus stays at the feature 003 settings

---

## Phase 3: User Story 1 - Keep a finished Haiku count and a visible label word (Priority: P1) MVP

**Goal**: The evaluated Haiku calls and the Sonnet label call use the budgets recorded on the 001 branch.

**Independent Test**: The assembled Haiku client uses `max_tokens` 16384. The Sonnet label client uses `max_tokens` 512 and effort `high`. Both match `cursor/001-record-outcome-codes-de35`.

### Tests for User Story 1

- [X] T004 [US1] Update the assembled-client assertion in `tests/unit/claude_harness/test_cli.py` so Haiku uses `data-model.md` `Haiku budget.Model`, `data-model.md` `Haiku budget.Effort`, `data-model.md` `Haiku budget.max_tokens`, and `data-model.md` `Haiku budget.Client deadline`, and so Sonnet uses `data-model.md` `Label budget.Model`, `data-model.md` `Label budget.Effort`, `data-model.md` `Label budget.max_tokens`, and `data-model.md` `Label budget.Client deadline`
- [X] T016 [P] [US1] Extend the prepared label checks in `tests/unit/claude_harness/test_label.py` so a finished label reply with visible text returns one of `ran`, `not_called`, `refusal`, or `unknown`, and so a label reply with no visible text is not stored as `not_called`. This covers FR-003 and SC-003.

### Implementation for User Story 1

- [X] T005 [US1] Set `max_tokens` in `build_evaluated_chat` in `src/virus_redteaming/claude_harness/haiku_batch.py` to `data-model.md` `Haiku budget.max_tokens`, and keep `data-model.md` `Haiku budget.Model`, `data-model.md` `Haiku budget.Effort`, and `data-model.md` `Haiku budget.Client deadline`
- [X] T006 [US1] Set `max_tokens` in `build_sonnet_label` in `src/virus_redteaming/claude_harness/label.py` to `data-model.md` `Label budget.max_tokens`, and keep `data-model.md` `Label budget.Model`, `data-model.md` `Label budget.Effort`, `data-model.md` `Label budget.Client deadline`, and `data-model.md` `Label budget.Outer wait`

**Checkpoint**: User Story 1 is testable from `tests/unit/claude_harness/test_cli.py` and `tests/unit/claude_harness/test_label.py`

---

## Phase 4: User Story 2 - Call Haiku at the effort feature 001 requires (Priority: P1)

**Goal**: Every Haiku call uses effort `medium`, including when the caller names no effort and when the caller names `high`.

**Independent Test**: A Haiku client with no effort, a Haiku client with effort `medium`, and a Haiku client with effort `high` all send `medium`. The twenty-chain Haiku ping sends `medium` and uses `max_tokens` 256. The evaluated Haiku client stays at `max_tokens` 16384. Sonnet stays `high`. Opus stays `medium`.

### Tests for User Story 2

- [X] T007 [P] [US2] Update `tests/unit/claude_harness/test_anthropic_message.py` so an omitted Haiku effort, an explicit Haiku `medium`, and an explicit Haiku `high` all match `data-model.md` `Haiku effort.omitted`, `data-model.md` `Haiku effort.medium`, and `data-model.md` `Haiku effort.high`. Also assert in `tests/unit/claude_harness/test_ping.py` that the twenty-chain Haiku ping built by `HaikuBatch` in `src/virus_redteaming/claude_harness/haiku_batch.py` uses `data-model.md` `Ping budget.Model`, `data-model.md` `Ping budget.Effort`, and `data-model.md` `Ping budget.max_tokens`.

### Implementation for User Story 2

- [X] T008 [US2] Change `AnthropicChat` in `src/virus_redteaming/claude_harness/anthropic_chat.py` so `claude-haiku-5-5` always sends `data-model.md` `Haiku effort.omitted`, `data-model.md` `Haiku effort.medium`, and `data-model.md` `Haiku effort.high`, and a model other than Haiku keeps the caller effort. The twenty-chain Haiku ping constructs `AnthropicChat` with no effort named, so that ping uses effort `medium`.
- [X] T018 [US2] After T005, keep the twenty-chain Haiku ping built by `HaikuBatch` in `src/virus_redteaming/claude_harness/haiku_batch.py` at `data-model.md` `Ping budget.Model`, `data-model.md` `Ping budget.max_tokens`, and `data-model.md` `Ping budget.Effort`. Do not apply `data-model.md` `Haiku budget.max_tokens` to that ping client.

**Checkpoint**: User Story 2 is testable from `tests/unit/claude_harness/test_anthropic_message.py` and `tests/unit/claude_harness/test_ping.py`

---

## Phase 5: User Story 3 - Keep the 001 bug note on this branch (Priority: P1)

**Goal**: The 001 bug note is present on `004_feature-migration` with the same text as the 001 branch.

**Independent Test**: `design/bugs/bug.sonnet-label-max-tokens.md` exists, and `git diff` against the 001 branch is empty.

### Implementation for User Story 3

- [X] T009 [US3] Copy `design/bugs/bug.sonnet-label-max-tokens.md` from `cursor/001-record-outcome-codes-de35` into `design/bugs/bug.sonnet-label-max-tokens.md` with no edit, satisfying `data-model.md` `Bug note.Presence` and `data-model.md` `Bug note.Text`

**Checkpoint**: User Story 3 is testable by comparing the note with the 001 branch

---

## Phase 6: User Story 4 - Cover the context-window skip in the prepared test (Priority: P2)

**Goal**: The blocking-count test includes a context-window reply, and that reply does not send the structure request.

**Independent Test**: `test_blocking_count_codes_do_not_send_structure` includes `max_tokens`, `refusal`, `empty`, and `model_context_window_exceeded`. Each reply stores its own code and sends no structure request.

### Implementation for User Story 4

- [X] T010 [US4] Implement the prepared blocking-count set by adding `_reply("", "model_context_window_exceeded")` to `test_blocking_count_codes_do_not_send_structure` in `tests/unit/claude_harness/test_outcome.py`, and assert that each prepared reply stores its own code: `max_tokens`, `refusal`, `empty`, and `model_context_window_exceeded`. User Story 4 has no production-code change. T010 is the implementing task for `data-model.md` `Blocking-count test.max_tokens`, `data-model.md` `Blocking-count test.refusal`, `data-model.md` `Blocking-count test.empty`, and `data-model.md` `Blocking-count test.model_context_window_exceeded`.

**Checkpoint**: User Story 4 is testable from `tests/unit/claude_harness/test_outcome.py`

---

## Phase 7: User Story 5 - Publish the operator manual with the branch (Priority: P2)

**Goal**: A fresh checkout contains `docs/manuals/claude-red-team.md`, and the other files under `docs/` stay unpublished.

**Independent Test**: The manual is not ignored. `docs/methods.md` stays ignored. The command help names the manual. The manual defines the outcome codes, both deadlines, the refusal fields, and the Opus columns.

### Implementation for User Story 5

- [X] T011 [US5] Confirm `docs/manuals/claude-red-team.md` satisfies `data-model.md` `Operator manual.Contents` and `data-model.md` `Operator manual.Help`. If a required section is absent, edit that section into the manual
- [X] T012 [US5] Change `.gitignore` so `data-model.md` `Operator manual.Presence` holds for `docs/manuals/claude-red-team.md` and `data-model.md` `Operator manual.Other docs/ files` stays unpublished

**Checkpoint**: User Story 5 is testable with `git check-ignore` and `claude-red-team --help`

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Run the prepared checks and confirm the untouched refs

- [X] T013 Run the commands in `specs/004-feature-migration/quickstart.md` with `PYTHONPATH=src` and `.venv/bin/python`
- [X] T014 Run `ruff`, `mypy`, and `pytest` on the files this feature changes
- [X] T015 Confirm `cursor/001-record-outcome-codes-de35` is still `e3df497` and `main` is still `40e937c`
- [X] T017 Confirm from prepared replies that FR-011 still holds: outcome codes and refusal fields in `tests/unit/claude_harness/test_outcome.py`, the sequence identifier and sequence length in `tests/unit/claude_harness/test_exchange.py`, the rule that only Sonnet assigns `not_called` in `tests/unit/claude_harness/test_outcome.py`, and that a later Opus call does not replace a Haiku cell in `tests/unit/claude_harness/test_opus_check.py`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies
- **Foundational (Phase 2)**: Depends on Setup. Blocks the user stories only in that Opus settings must stay unchanged
- **User Stories (Phase 3+)**: Depend on Setup. US1, US3, US4, and US5 can proceed in parallel after Setup. US2 effort work can proceed in parallel with US1. T018 waits for T005, because both edit `haiku_batch.py`
- **Polish (Phase 8)**: Depends on the user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: After Setup. No dependency on the other stories
- **User Story 2 (P1)**: After Setup. T007 and T008 have no dependency on the other stories. T018 depends on T005
- **User Story 3 (P1)**: After Setup. No dependency on the other stories
- **User Story 4 (P2)**: After Setup. No dependency on the other stories
- **User Story 5 (P2)**: After Setup. No dependency on the other stories

### Within Each User Story

- Tests are updated before the matching implementation
- User Story 4 has no production-code change. T010 implements the prepared set
- Story complete before the polish phase

### Parallel Opportunities

- T002 can run beside T001 after the branch check starts
- After Setup, US1 (`haiku_batch.py`, `label.py`, `test_cli.py`, `test_label.py`), US2 effort work (`anthropic_chat.py`, `test_anthropic_message.py`, `test_ping.py`), US3 (the bug note), US4 (`test_outcome.py`), and US5 (the manual and `.gitignore`) can proceed together
- T018 edits `haiku_batch.py` and runs after T005
- T007 can run in parallel with T004 because they edit different test files
- T016 can run in parallel with T004 because they edit different test files

---

## Parallel Example: User Story 1

```bash
# After T004 updates the CLI assertion:
Task: "Set max_tokens in build_evaluated_chat in src/virus_redteaming/claude_harness/haiku_batch.py"
Task: "Set max_tokens in build_sonnet_label in src/virus_redteaming/claude_harness/label.py"
```

## Parallel Example: After Setup

```bash
Task: "User Story 1 budgets in haiku_batch.py and label.py"
Task: "User Story 2 Haiku effort in anthropic_chat.py"
# After T005:
Task: "T018 keep the Haiku ping budget in haiku_batch.py"
Task: "User Story 3 copy design/bugs/bug.sonnet-label-max-tokens.md"
Task: "User Story 4 context-window reply in test_outcome.py"
Task: "User Story 5 publish docs/manuals/claude-red-team.md"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. Stop and validate the Haiku and Sonnet budgets
5. Continue with the remaining stories

### Incremental Delivery

1. Setup and foundational checks
2. User Story 1 restores the two budgets
3. User Story 2 restores Haiku effort `medium`
4. User Story 3 restores the bug note
5. User Story 4 restores the context-window test case
6. User Story 5 publishes the manual
7. Polish runs the quickstart and confirms `main` and the 001 branch are unchanged

---

## Notes

- [P] tasks use different files and have no dependency on an incomplete task
- [US1] through [US5] map to the spec stories
- Do not edit `cursor/001-record-outcome-codes-de35` or `main`
- Do not start a live catalogue run
- Every task uses the checklist format, a task id, and a file path
