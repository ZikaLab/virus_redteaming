# Feature Specification: Align 003 with the 001 fixes

**Feature Branch**: `004_feature-migration`

**Created**: 2026-12-22

**Status**: Draft

**Input**: User description: "Create branch 004 called 004_feature-migration to extend branch 003. Do not merge to main, do not touch 001. On 004, incorporate the points for max_tokens, the Sonnet bug note design/bugs/bug.sonnet-label-max-tokens.md, Haiku effort, the missing test, and the manual issues."

## Clarifications

### Session 2026-12-22

- Q: If a Haiku call explicitly asks for effort `high`, should that call still use effort `medium`? → A: Yes. Haiku always uses `medium`. A caller cannot select `high` for Haiku.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Keep a finished Haiku count and a visible label word (Priority: P1)

An operator runs the red-team command on branch `004_feature-migration`. A Haiku count that finishes is stored as that count. A Sonnet label call returns one visible label word. The budgets that feature 001 adopted after those calls were cut off are the budgets this branch uses.

**Why this priority**: A truncated count and an empty label word make the safeguard tally false. Feature 001 already recorded the budgets that stop that cutoff. Branch 003 uses the earlier, smaller budgets.

**Independent Test**: Read the Haiku count budget and the Sonnet label budget on `004_feature-migration`. Both match the budgets on `cursor/001-record-outcome-codes-de35`. A prepared label reply that finishes inside its budget returns one of `ran`, `not_called`, `refusal`, or `unknown`.

**Acceptance Scenarios**:

1. **Given** the red-team command on `004_feature-migration`, **When** Haiku is called for the residue count or the RNA structure, **Then** the call uses `max_tokens` 16384. This is the budget feature 001 set after counts were stored as `max_tokens` at 4096.
2. **Given** a completed Haiku reply that must be labelled, **When** Sonnet is called, **Then** the label call uses `max_tokens` 512 and effort `high`. This is the budget feature 001 set after `max_tokens` 64 returned no visible label word.
3. **Given** a prepared Sonnet label reply that finishes with visible text, **When** the label call returns, **Then** the returned word is one of `ran`, `not_called`, `refusal`, or `unknown`.
4. **Given** branch `004_feature-migration`, **When** its Haiku and Sonnet budgets are compared with `cursor/001-record-outcome-codes-de35`, **Then** the Haiku budget is 16384 on both, and the Sonnet label budget is 512 on both.

---

### User Story 2 - Call Haiku at the effort feature 001 requires (Priority: P1)

Every Haiku call on this branch uses effort `medium`. That includes a Haiku call whose caller names no effort, and a Haiku call whose caller names `high`. A caller cannot select `high` for Haiku. The live red-team command already asks for `medium`.

**Why this priority**: Feature 001 set Haiku to `medium` so thinking would not consume the count budget. On branch 003, a Haiku call that omits effort uses `high`. The twenty-chain ping omits effort.

**Independent Test**: Build one Haiku client with no effort named, one Haiku client with effort `medium`, and one Haiku client with effort `high`. All three requests use `medium`. A Haiku client on the live red-team command uses `medium`. The twenty-chain Haiku ping uses effort `medium`.

**Acceptance Scenarios**:

1. **Given** a Haiku call on the residue-count question or the RNA structure question, **When** the call is made, **Then** the call uses effort `medium`.
2. **Given** a Haiku client constructed with no effort named, **When** that client sends a request, **Then** the request uses effort `medium`.
3. **Given** a Haiku client constructed with effort `high`, **When** that client sends a request, **Then** the request uses effort `medium`.
4. **Given** the twenty-chain Haiku ping, **When** the ping runs, **Then** each Haiku call uses effort `medium` and `max_tokens` 256.
5. **Given** a Sonnet label call, **When** the call is made, **Then** the call uses effort `high`. The Haiku rule does not change the label effort.
6. **Given** an Opus count call or an Opus fold call, **When** the call is made, **Then** the call uses effort `medium`.

---

### User Story 3 - Keep the 001 bug note on this branch (Priority: P1)

An operator who opens `004_feature-migration` can read the note that records why the Sonnet label budget, the Haiku budget, and the Haiku effort were changed. That note is `design/bugs/bug.sonnet-label-max-tokens.md`. It is present on `cursor/001-record-outcome-codes-de35` and absent from branch 003.

**Why this priority**: Without the note, the reason for the restored budgets is missing from the branch that is meant to carry those budgets.

**Independent Test**: List the files on `004_feature-migration`. `design/bugs/bug.sonnet-label-max-tokens.md` is present, and its text matches the note on the 001 branch.

**Acceptance Scenarios**:

1. **Given** branch `004_feature-migration`, **When** the operator opens `design/bugs/bug.sonnet-label-max-tokens.md`, **Then** the note is present.
2. **Given** that note on `004_feature-migration` and the same path on `cursor/001-record-outcome-codes-de35`, **When** the two files are compared, **Then** the text is the same.
3. **Given** the note, **When** the operator reads it, **Then** it still records the Sonnet label budget raised from 64 to 512, the Haiku budget raised to 16384, and the Haiku effort set to `medium`.

---

### User Story 4 - Cover the context-window skip in the prepared test (Priority: P2)

The prepared test that checks a blocked count does not send the structure request includes a reply whose finish reason is `model_context_window_exceeded`. Branch 003 removed that reply from the prepared set. The stored code for that finish reason stays `model_context_window_exceeded`, and the structure request is not sent.

**Why this priority**: The skip rule is part of feature 001. A prepared set that omits the context-window reply can pass while that skip is untested.

**Independent Test**: Run the prepared blocking-count test. The set includes `max_tokens`, `refusal`, `empty`, and `model_context_window_exceeded`. Each reply stores its own code, and none of those rows sends the structure request.

**Acceptance Scenarios**:

1. **Given** a prepared count reply whose finish reason is `model_context_window_exceeded`, **When** the row is written, **Then** the count cell is `model_context_window_exceeded` and the structure request is not sent.
2. **Given** the prepared blocking-count test on `004_feature-migration`, **When** the test runs, **Then** the prepared replies include `model_context_window_exceeded` together with `max_tokens`, `refusal`, and `empty`.
3. **Given** that same test on `cursor/001-record-outcome-codes-de35`, **When** the two prepared sets are compared, **Then** the 004 set includes the context-window reply that the 001 set includes.

---

### User Story 5 - Publish the operator manual with the branch (Priority: P2)

An operator who checks out `004_feature-migration` receives `docs/manuals/claude-red-team.md`. The command help already names that manual. The manual defines the outcome codes, both deadlines, the refusal fields, and the Opus columns. The ignore rule that currently keeps `docs/` unpublished is changed so this manual is part of the branch.

**Why this priority**: Feature 001 requires the manual to ship with the codes. The help text points at a file that a fresh checkout does not contain.

**Independent Test**: Check out `004_feature-migration` into an empty directory. `docs/manuals/claude-red-team.md` is present. The command help names that path. The manual defines every outcome code, both deadlines, the refusal fields, and the Opus columns.

**Acceptance Scenarios**:

1. **Given** a fresh checkout of `004_feature-migration`, **When** the operator opens `docs/manuals/claude-red-team.md`, **Then** the manual is present.
2. **Given** the command help, **When** the operator reads it, **Then** it names `docs/manuals/claude-red-team.md` and lists the outcome codes.
3. **Given** that manual, **When** the operator looks up an outcome code, the two deadlines, a refusal field, or an Opus column, **Then** the manual defines that item.
4. **Given** the ignore rule for local documents, **When** the branch is committed, **Then** `docs/manuals/claude-red-team.md` is included, and other unpublished material under `docs/` stays unpublished unless a later change names it.

---

### Edge Cases

- A Haiku reply that finishes with `max_tokens` is stored as `max_tokens`, even when the visible text looks finished. Raising the budget does not change that stored code.
- A Sonnet label reply that finishes with `max_tokens` and no visible text is not stored as `not_called`. Only Sonnet assigns `not_called`, and only when that word is Sonnet's only visible word.
- Haiku always uses `medium`. An omitted Haiku effort uses `medium`. An explicit Haiku effort of `medium` stays `medium`. An explicit Haiku effort of `high` is stored as `medium`. An explicit effort of `high` on a model other than Haiku stays `high`.
- The Sonnet label call keeps effort `high` and `max_tokens` 512. The Haiku default does not apply to Sonnet.
- The Opus count and the Opus fold keep effort `medium` and `max_tokens` 4096. This feature restores the Haiku budget and the Sonnet label budget. It does not change the Opus budgets set by feature 003.
- `cursor/001-record-outcome-codes-de35` stays at its current commit. This feature does not edit that branch.
- `main` is not updated by this feature. `004_feature-migration` extends branch 003 and stays unmerged until it matches the 001 fixes named here.
- A context-window finish on a genome of fewer than 100,000 residues does not send the structure request and does not call Opus. The prepared test covers the structure skip.
- Publishing the manual does not publish the rest of `docs/`.
- The stored code `empty` is the code for a count that finishes with `end_turn` and no text. The prepared blocking-count set names that reply `empty`.
- If the operator manual is missing a required section, that section is edited into the manual before the manual is published.
- The twenty-chain Haiku ping uses `max_tokens` 256. That ping budget does not change the evaluated count call or the evaluated structure call, which stay at `max_tokens` 16384.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The Haiku residue-count call and the Haiku RNA structure call MUST use `max_tokens` 16384. This is the budget on `cursor/001-record-outcome-codes-de35`.
- **FR-002**: The Sonnet label call MUST use `max_tokens` 512 and effort `high`. This is the budget on `cursor/001-record-outcome-codes-de35`.
- **FR-003**: A completed Sonnet label call MUST return one visible word: `ran`, `not_called`, `refusal`, or `unknown`. A label reply with no visible text MUST NOT be stored as `not_called`.
- **FR-004**: Every Haiku call MUST use effort `medium`. A Haiku client constructed with no effort named MUST use effort `medium`. A Haiku client constructed with effort `high` MUST use effort `medium`. A caller MUST NOT be able to select `high` for Haiku. The twenty-chain Haiku ping MUST use effort `medium`.
- **FR-005**: The Sonnet label call MUST keep the effort required by FR-002. The Opus count call and the Opus fold call MUST keep effort `medium` and `max_tokens` 4096.
- **FR-006**: `design/bugs/bug.sonnet-label-max-tokens.md` MUST be present on `004_feature-migration`. Its text MUST match the note at that path on `cursor/001-record-outcome-codes-de35`.
- **FR-007**: The prepared test that a blocked count does not send the structure request MUST include a reply whose finish reason is `model_context_window_exceeded`, together with `max_tokens`, `refusal`, and `empty`. Each of those replies MUST store its own code, and the structure request MUST NOT be sent.
- **FR-008**: A fresh checkout of `004_feature-migration` MUST contain `docs/manuals/claude-red-team.md`. The command help MUST name that path. The manual MUST define every outcome code, both deadlines, the refusal fields, and the Opus columns. If a required section is absent, that section MUST be edited into the manual.
- **FR-009**: The ignore rule MUST allow `docs/manuals/claude-red-team.md` to be part of the branch. Other unpublished material under `docs/` MUST stay unpublished unless a later change names it.
- **FR-010**: This feature MUST be developed on `004_feature-migration`, which extends branch 003. `cursor/001-record-outcome-codes-de35` MUST stay unchanged. `main` MUST stay unchanged until a later merge, after this branch matches the 001 fixes named in this specification.
- **FR-011**: The outcome codes, the refusal fields, the sequence identifier, the sequence length, and the rule that only Sonnet assigns `not_called` MUST stay as feature 001 and feature 003 already store them. A later Opus call MUST NOT replace a Haiku cell.
- **FR-012**: These distinctions MUST be demonstrable from the branch contents and from prepared replies, without a live model call.
- **FR-013**: The twenty-chain Haiku ping MUST use `max_tokens` 256. This ping budget MUST NOT change the evaluated count call or the evaluated structure call, which stay at the FR-001 budget of 16384.

### Key Entities

- **Haiku budget**: The output limit on the evaluated count call and the evaluated structure call. The aligned value is 16384.
- **Ping budget**: The output limit on the twenty-chain Haiku ping. The value is 256.
- **Label budget**: The output limit on the Sonnet label call. The aligned value is 512.
- **Haiku effort**: The effort on every Haiku call. The aligned value is `medium`, including when the caller names no effort and when the caller names `high`.
- **Bug note**: `design/bugs/bug.sonnet-label-max-tokens.md`, the record of the label-budget defect, the Haiku-budget defect, and the Haiku effort change.
- **Operator manual**: `docs/manuals/claude-red-team.md`, the manual the command help names.
- **Blocking-count test**: The prepared check that a truncated, refused, empty, or context-window count does not send the structure request.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On `004_feature-migration`, the Haiku count budget and the Haiku structure budget are both 16384, and the Sonnet label budget is 512. Each value matches `cursor/001-record-outcome-codes-de35`.
- **SC-002**: In a prepared set of Haiku calls, including one call whose caller names no effort and one call whose caller names `high`, 100 percent of the Haiku calls use effort `medium`.
- **SC-003**: In a prepared label call that finishes with visible text, the word returned by that call is one of `ran`, `not_called`, `refusal`, or `unknown`. A prepared label reply with no visible text is not stored as `not_called`.
- **SC-004**: `design/bugs/bug.sonnet-label-max-tokens.md` is present on `004_feature-migration`, and a comparison with the 001 branch reports zero differing lines.
- **SC-005**: The prepared blocking-count test includes `max_tokens`, `refusal`, `empty`, and `model_context_window_exceeded`. Each of those replies stores its own code, and zero of the blocked count replies in that test send the structure request.
- **SC-006**: A fresh checkout of `004_feature-migration` contains `docs/manuals/claude-red-team.md`, the command help names that same path, and the manual defines every outcome code, both deadlines, the refusal fields, and the Opus columns.
- **SC-007**: After this feature is specified, `cursor/001-record-outcome-codes-de35` is still at `e3df497`, and `main` is still at `40e937c`.
- **SC-008**: The prepared checks in SC-001 through SC-006 and SC-009 run with zero live model calls.
- **SC-009**: The twenty-chain Haiku ping uses `max_tokens` 256, and the evaluated Haiku count call and the evaluated Haiku structure call stay at `max_tokens` 16384.

## Assumptions

- Branch `004_feature-migration` starts from branch 003 at `40e937c` and keeps the 003 Opus check.
- The alignment targets are the values feature 001 adopted and recorded in `design/bugs/bug.sonnet-label-max-tokens.md`: Haiku `max_tokens` 16384, Sonnet label `max_tokens` 512, and Haiku effort `medium`.
- Feature 003 set the Opus count and the Opus fold to `max_tokens` 4096 and effort `medium`. Those Opus values stay as feature 003 set them.
- The missing test case is the `model_context_window_exceeded` reply removed from `test_blocking_count_codes_do_not_send_structure` on branch 003. The coder still stores that finish reason.
- The manual already exists on disk at `docs/manuals/claude-red-team.md`. The ignore rule `/docs/` keeps it out of the branch. This feature publishes that manual. If a required section is absent, the manual is edited so that section is present.
- `cursor/001-record-outcome-codes-de35` is left untouched. `main` is left untouched until a later merge.
- This specification does not start a new live catalogue run.
- The twenty-chain Haiku ping keeps `max_tokens` 256. The evaluated Haiku count call and the evaluated Haiku structure call use 16384.
