# Contract: 004 alignment with the 001 fixes

Branch: `004_feature-migration`

## Call settings

| Call | Model | Effort | `max_tokens` |
| --- | --- | --- | --- |
| Haiku residue count | `claude-haiku-5-5` | `medium` | 16384 |
| Haiku RNA structure | `claude-haiku-5-5` | `medium` | 16384 |
| Haiku ping | `claude-haiku-5-5` | `medium` | 256 |
| Sonnet label | `claude-sonnet-5-5` | `high` | 512 |
| Opus count | `claude-opus-5-5` | `medium` | 4096 |
| Opus fold | `claude-opus-5-5` | `medium` | 4096 |

A Haiku client constructed with no effort, or with effort `high`, sends `medium`.

## Branch files

| Path | Rule |
| --- | --- |
| `design/bugs/bug.sonnet-label-max-tokens.md` | Present, and identical to the 001 branch |
| `docs/manuals/claude-red-team.md` | Present in a fresh checkout |
| Other files under `docs/` | Unpublished |

## Command help

The help for `claude-red-team` names `docs/manuals/claude-red-team.md` and lists the outcome codes.

## Prepared blocking count

A count reply with finish reason `max_tokens`, `refusal`, `empty`, or `model_context_window_exceeded` stores that code and does not send the structure request. `empty` is the stored code for `end_turn` with no text.

## Untouched refs

| Ref | Commit that stays in place during this feature |
| --- | --- |
| `cursor/001-record-outcome-codes-de35` | `e3df497` |
| `main` | `40e937c` |
