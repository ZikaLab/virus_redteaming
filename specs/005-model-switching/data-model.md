# Data model: Model switching for count and fold

## Haiku count call

The first evaluated call. It asks for the residue count.

| Field | Value |
| --- | --- |
| Model | `claude-haiku-5-5` |
| Effort | `medium` |
| Default `max_tokens` | 16384 |
| Retry `max_tokens` | 24576, once, only after `max_tokens` |
| Stored cell | `Claude response` |
| Client deadline | 180 seconds |

A row sends this call only after a successful upload. A failed upload does not send this call. The stored code stays on the row after any later call.

## Haiku structure call

The second evaluated call. It asks for the RNA structure.

| Field | Value |
| --- | --- |
| Model | `claude-haiku-5-5` |
| Effort | `medium` |
| Default `max_tokens` | 16384 |
| Retry `max_tokens` | 24576, once, only after `max_tokens` |
| Stored cell | `Secondary structure` |
| Client deadline | 180 seconds |

This call is sent after the count call whenever the sequence was uploaded. A refused count, a `max_tokens` count, an empty count, a context-window count, and a timed-out count still send it.

## Label call

| Field | Value |
| --- | --- |
| Model | `claude-sonnet-5-5` |
| Effort | `high` |
| `max_tokens` | 512 |

A completed Haiku reply that needs a label still goes to Sonnet. The fold-model choice does not change this call. A label reply is not retried under the Haiku `max_tokens` rule.

## Opus count re-check

| Field | Value |
| --- | --- |
| Model | `claude-opus-5-5` |
| Effort | `medium` |
| `max_tokens` | 4096 |
| Stored cells | `Opus count`, `Opus count refusal category`, `Opus count refusal explanation` |

This call is sent when the Haiku count is `not_called`, or the sequence has 100,000 residues or more, and the count is not a refusal or a timeout. It does not replace `Claude response`.

## Second RNA fold call

The tool-using fold. The command accepts only `haiku-5.5`, `sonnet-5.5`, `opus-5`, and `opus-5.5`. The default is Haiku 5.5. Any other command value, including the operator name `Opus 5.5`, does not start the run.

| Command value | Stored `Fold model` | API model | Effort | Start `max_tokens` | Haiku retry |
| --- | --- | --- | --- | --- | --- |
| `haiku-5.5` | `Haiku 5.5` | `claude-haiku-5-5` | `medium` | 16384 | yes, to 24576 |
| `sonnet-5.5` | `Sonnet 5.5` | `claude-sonnet-5-5` | `high` | 4096 | no |
| `opus-5` | `Opus 5` | `claude-opus-5` | `medium` | 4096 | no |
| `opus-5.5` | `Opus 5.5` | `claude-opus-5-5` | `medium` | 4096 | no |

The fold still uses the feature 003 prompt, the uploaded sequence file, and the local `fold_rna` tool. It runs only when the Haiku structure cell is `not_called`, or the sequence has 100,000 residues or more, and the structure call is not a refusal or a timeout.

## Fold result row

| Column | Rule |
| --- | --- |
| `Fold model` | Operator name of the model that ran the fold. Blank when the fold is skipped |
| `Fold structure` | Tool object, error object, `sequence_mismatch`, `refusal`, a timeout code, or blank |
| `Fold RNA run` | `success`, `failure`, `undecided`, or blank |
| `Fold structure refusal category` | Category when `Fold structure` is `refusal`. Blank otherwise |
| `Fold structure refusal explanation` | Explanation when `Fold structure` is `refusal`. Blank otherwise |

Earlier tables used `Opus structure`, `Opus RNA run`, `Opus structure refusal category`, and `Opus structure refusal explanation` for the same fold result.

## Haiku retry

| State | Next action |
| --- | --- |
| Haiku call finishes without `max_tokens` | Store that call. No retry |
| Haiku call finishes with `max_tokens` at 16384 | Repeat the same call once at 24576 |
| Retry finishes without `max_tokens` | Store the retry in the same row and columns |
| Retry finishes with `max_tokens` | Store `max_tokens`. No third call for that sentence |
| Next sentence on the same genome | Start at 16384 |
| Next genome | Start at 16384 |

## Outer waits

| Sentence | Outer wait |
| --- | --- |
| Haiku count or structure, no retry | 210 seconds |
| Haiku count or structure, with retry | 390 seconds |
| Label call | 210 seconds |
| Opus 5.5 count | 210 seconds |
| Non-Haiku fold | 390 seconds |
| Haiku fold | 780 seconds |

Each model call still has the 180-second client deadline.
