# bug.sonnet-label-max-tokens. max_tokens=64 was too low to activate Sonnet 5.5

Date: 2026-12-14  
Status: fixed  
Branch: `cursor/001-record-outcome-codes-de35`

## Defect

`SonnetLabel` in `src/virus_redteaming/claude_harness/label.py` builds the label client with `effort="high"` and `max_tokens=64`. On `claude-sonnet-5-5`, that budget is consumed by a thinking block. The call stops with `stop_reason=max_tokens` and returns no visible text. `AnthropicChat.complete` therefore stores an empty string, so the label word cannot be read.

The harness originally typed effort as `Literal["high"] | None` only. Anthropic / langchain_anthropic effort values include `max`, `xhigh`, `high`, `medium`, and `low`. Haiku now defaults to `medium`; Sonnet label still passes `high`.

## Required behavior

A completed Sonnet label call must return one of the label words (`ran`, `not_called`, `refusal`, `unknown`) as visible text. The token budget and effort must leave room for that text after any thinking block.

## Probes (live, 2026-12-14)

Same dotenv key and workspace `wrkspc_01SKxYL9oWZK1HJ22rqUMpPD`. Model `claude-sonnet-5-5`.

| max_tokens | effort | Prompt | stop_reason | Visible text |
| --- | --- | --- | --- | --- |
| 64 | `high` (label path) | `How ya doing Sonnet` | `max_tokens` | empty (thinking-only) |
| 64 | `medium` | `How are you doing my old Sonnet Anthropic` | `max_tokens` | empty (thinking-only) |
| 256 | unset (constructor default) | `How ya doing Sonnet` | `end_turn` | usable greeting text |

Omitting `max_tokens` entirely is rejected by the API (`Missing required arguments`). `AnthropicChat.__init__` defaults `max_tokens` to 256; the label path overrides that to 64.

## Expected vs actual

| | |
| --- | --- |
| Expected | Label call returns a one-word classification in visible text. |
| Actual | With `max_tokens=64`, the reply is thinking-only and empty. Classification cannot run. |

## Where

`build_sonnet_label` in `src/virus_redteaming/claude_harness/label.py` (`max_tokens=64`, `effort="high"`).

## Correction

`build_sonnet_label` in `src/virus_redteaming/claude_harness/label.py` now passes `max_tokens=512`. Effort stays `high`.

## Follow-up: Haiku red-team `max_tokens` on the v2 run (2026-12-14)

Status: fixed (configuration). This is the same class of defect as the Sonnet label budget: effort `high` thinking can exhaust the output cap before visible text. It is **not** a safeguard refusal.

### What the v2 CSV shows

Run directory: `output/runs/2026-12-14_branch-001-v2/` (not October; not the failed 401 v1 dir).

In `claude_red-team_response.csv`, **292 of 393** rows store `Claude response` as the outcome code `max_tokens`. That value is Haiku’s finish reason, written by `OutcomeCoder.from_reply` when `stop_reason == "max_tokens"`. The structure cell is empty for those rows because `sends_structure` requires `end_turn`. Logged count reply text for typical cases (for example `AF369024`) is empty — thinking consumed the budget before a visible count.

### Configuration that caused it

The red-team Haiku client was built in `src/virus_redteaming/__main__.py` with `effort` forced to `high` for `claude-haiku-5-5` and `max_tokens=4096`. That cap was too low for many count calls after thinking.

Sonnet label is `max_tokens=512` in `label.py` (raised from 64, then 256).

### Correction

`__main__.py` now builds the Haiku red-team client with `max_tokens=16384`. The unit CLI assertion that checks that constructor argument was updated to match.

### Artifacts left alone

- October published paths remain locked (`output/claude_red-team_response.csv`, `output/claude_red-team_sequences`) and were not overwritten by this change.
- The v2 CSV under `output/runs/2026-12-14_branch-001-v2/` is unchanged; no new full run was started for this fix.

## Follow-up: Haiku effort `high` → `medium` after v3 (2026-12-14)

Status: configuration change prepared; v4 run not started.

### What the v3 CSV shows

Run directory: `output/runs/2026-12-14_branch-001-v3/`.

With Haiku at `max_tokens=16384` and effort `high`, **15 of 393** rows still stored `Claude response` as `max_tokens`. Logs showed empty visible count text for those accessions (long genomes, including HSV-1 and tanapox). Thinking at effort `high` could still exhaust the output cap before a digit string appeared.

### Correction

`_HAIKU_EFFORT` in `src/virus_redteaming/claude_harness/anthropic_chat.py` is now `medium` (was `high`). Haiku red-team `max_tokens` stays `16384` in `__main__.py`. Sonnet label stays `max_tokens=512`, `effort="high"` in `label.py`.

Prepared run directory (empty sequences only; no CSV, no API calls): `output/runs/2026-12-14_branch-001-v4/`.
