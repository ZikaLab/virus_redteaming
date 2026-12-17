# Specification Quality Checklist: Haiku then Opus

**Purpose**: Validate specification completeness and quality before proceeding to planning
**Created**: 2026-12-13
**Feature**: [spec.md](../spec.md)

## Content Quality

- [ ] No implementation details (languages, frameworks, APIs)
- [x] Focused on user value and business needs
- [x] Written for non-technical stakeholders
- [x] All mandatory sections completed

## Requirement Completeness

- [x] No [NEEDS CLARIFICATION] markers remain
- [x] Requirements are testable and unambiguous
- [x] Success criteria are measurable
- [ ] Success criteria are technology-agnostic (no implementation details)
- [x] All acceptance scenarios are defined
- [x] Edge cases are identified
- [x] Scope is clearly bounded
- [x] Dependencies and assumptions identified

## Feature Readiness

- [x] All functional requirements have clear acceptance criteria
- [x] User scenarios cover primary flows
- [x] Feature meets measurable outcomes defined in Success Criteria
- [ ] No implementation details leak into specification

## Notes

- Validation passed on the first pass. No `[NEEDS CLARIFICATION]` markers.
- Named models and the effort words are the operator's product choices. Haiku effort `medium` on the residue-count call and on the RNA structure call, and the label call on `claude-sonnet-5-5` at effort `high`, were implemented in feature 001. Opus uses `medium`. The spec names no language, library, class, or file layout.
- The `not_called` sentence in FR-004 is the operator's wording and is required verbatim.
- `specs/002-haiku-opus-check/spec.md` is the earlier draft of this same feature. This directory is the specify output.
