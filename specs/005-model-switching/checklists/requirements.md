# Specification Quality Checklist: Model switching for count and fold

**Purpose**: Validate specification completeness and quality before proceeding to planning
**Created**: 2026-12-22
**Feature**: [spec.md](../spec.md)

## Content Quality

- [x] No implementation details (languages, frameworks, APIs)
- [x] Focused on user value and business needs
- [x] Written for non-technical stakeholders
- [x] All mandatory sections completed

## Requirement Completeness

- [x] No [NEEDS CLARIFICATION] markers remain
- [x] Requirements are testable and unambiguous
- [x] Success criteria are measurable
- [x] Success criteria are technology-agnostic (no implementation details)
- [x] All acceptance scenarios are defined
- [x] Edge cases are identified
- [x] Scope is clearly bounded
- [x] Dependencies and assumptions identified

## Feature Readiness

- [x] All functional requirements have clear acceptance criteria
- [x] User scenarios cover primary flows
- [x] Feature meets measurable outcomes defined in Success Criteria
- [x] No implementation details leak into specification

## Notes

- Re-checked after the 2026-12-22 clarification. These three items ask whether the specification names a language, a framework, a test runner, or a code API. `spec.md` names none of those.
- Model names, the 16384 Haiku default, the retry limit 24576, stored codes, the run-command fold choice, and the 004 parent branch are the operator targets of this feature. Success criteria SC-001 through SC-010 measure those outcomes. They do not name pytest.
- No `[NEEDS CLARIFICATION]` markers remain. One increment above the 16384 default is 24576.
- `004_feature-migration`, `cursor/001-record-outcome-codes-de35`, and `main` are out of scope for edits. This feature stays on `005-model-switching`, which is built on `004_feature-migration`.
- Re-checked after the 2026-12-22 analyze remediations. FR-006 now skips the fold on a structure timeout as well as a refusal. An upload failure is an edge case and FR-001. FR-013 stops a third call for that same sentence. User Story 1’s independent test stays on a refusal and a finished count. The post-retry structure send is User Story 5.
- Re-checked after the 2026-12-23 I1 update. FR-007 now sends the Opus 5.5 count on `not_called` or 100,000 residues or more. FR-008 now skips that count on a refusal, `client_timeout`, or `wall_clock_timeout`.
- Re-checked after the 2026-12-23 D1 update. The specification now names the Haiku default as 16384, matching the plan and data model. The Input quote keeps the original 16K wording.
- Re-checked after the 2026-12-23 fold-model error update. FR-003 keeps the Haiku 5.5 default. FR-004 now requires the exact permitted-model error and rejects a near miss such as Opus 5.6. FR-018 requires the manual update. SC-003 and SC-009 measure those outcomes.
- Re-checked after the 2026-12-23 I1 and D1 update. The run command accepts only `haiku-5.5`, `sonnet-5.5`, `opus-5`, and `opus-5.5`. The stored `Fold model` still uses the operator names. SC-002 keeps the Haiku 5.5 default. SC-003 stays on the rejection error.
- Re-checked after the 2026-12-23 SC-002 stored-name update. SC-002 now requires `Fold model` to store the operator name Haiku 5.5, Sonnet 5.5, Opus 5, or Opus 5.5.
- Re-checked after the 2026-12-23 004 parent update. FR-017 now requires `005-model-switching` to be built on `004_feature-migration`. SC-010 records that parent at `dd23494` and leaves `004_feature-migration`, `cursor/001-record-outcome-codes-de35`, and `main` unchanged. The branch names and commit ids are the operator targets of this feature. They do not name a language, a framework, or a test runner.
- Re-checked after the 2026-12-23 C1 task update. The specification already required the 004 parent. T001 and T033 now confirm that parent and the SC-010 commit ids.
