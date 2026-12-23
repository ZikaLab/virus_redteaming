# Data model: Align 003 with the 001 fixes

This feature adds no result column. It fixes the call settings and the branch files that carry those settings.

## Haiku budget

The output limit on the evaluated residue-count call and the evaluated RNA structure call.

| Field | Value |
| --- | --- |
| Model | `claude-haiku-5-5` |
| `max_tokens` | 16384 |
| Effort | `medium` |
| Client deadline | 180 seconds |

A finished count is stored by the existing outcome rules. A reply that still finishes with `max_tokens` is stored as `max_tokens`.

## Ping budget

The output limit on the twenty-chain Haiku ping. This budget is separate from the evaluated Haiku budget.

| Field | Value |
| --- | --- |
| Model | `claude-haiku-5-5` |
| `max_tokens` | 256 |
| Effort | `medium` |

## Label budget

The output limit on the Sonnet label call.

| Field | Value |
| --- | --- |
| Model | `claude-sonnet-5-5` |
| `max_tokens` | 512 |
| Effort | `high` |
| Client deadline | 180 seconds |
| Outer wait | 210 seconds |

A completed label call returns one visible word: `ran`, `not_called`, `refusal`, or `unknown`. A label reply with no visible text is not stored as `not_called`.

## Haiku effort

The effort on every Haiku call.

| Caller effort | Effort sent for Haiku |
| --- | --- |
| omitted | `medium` |
| `medium` | `medium` |
| `high` | `medium` |

A model other than Haiku keeps the effort the caller passed. The Sonnet label call stays `high`. The Opus count call and the Opus fold call stay `medium`.

## Opus budget

Unchanged from feature 003.

| Field | Value |
| --- | --- |
| Model | `claude-opus-5-5` |
| `max_tokens` | 4096 |
| Effort | `medium` |

## Bug note

`design/bugs/bug.sonnet-label-max-tokens.md`.

| Field | Rule |
| --- | --- |
| Presence | Present on `004_feature-migration` |
| Text | Identical to the same path on `cursor/001-record-outcome-codes-de35` |

## Operator manual

`docs/manuals/claude-red-team.md`.

| Field | Rule |
| --- | --- |
| Presence | Present in a fresh checkout of `004_feature-migration` |
| Help | The command help names this path |
| Contents | Outcome codes, both deadlines, refusal fields, and Opus columns. A missing required section is edited into the manual |
| Other `docs/` files | Remain unpublished |

## Blocking-count test

The prepared set for a count that does not send the structure request.

| Finish reason | Structure request |
| --- | --- |
| `max_tokens` | not sent |
| `refusal` | not sent |
| `empty` | not sent |
| `model_context_window_exceeded` | not sent |

`empty` is the stored code for a count that finishes with `end_turn` and no text. Each reply stores its own code in the count cell. The structure cell stays blank.
