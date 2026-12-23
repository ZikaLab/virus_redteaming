# 0010. Model switching, structure send, and Haiku retry

Date: 2026-12-23  
Status: accepted

## Context

Feature 004 restored the 001 Haiku budget of 16384 on the 003 line. A refused, truncated, empty, or context-window count still skipped the Haiku structure call. The second RNA fold ran only on Opus 5.5. A Haiku reply that hit `max_tokens` stopped that sentence.

`specs/005-model-switching/spec.md` changes those three behaviours. The fold model is chosen on the run command. The stored fold columns take neutral names. The Opus 5.5 count re-check and the Sonnet label call stay.

## Decision

After a successful upload, the workflow always sends the Haiku structure call. `OutcomeCoder.sends_structure` no longer requires `end_turn` with text.

`--fold-model` accepts only `haiku-5.5`, `sonnet-5.5`, `opus-5`, and `opus-5.5`. The default is `haiku-5.5`. Any other value stops the command before a genome call. The response is only `haiku-5.5`, `sonnet-5.5`, `opus-5`, and `opus-5.5` are permitted. When the fold is sent, `Fold model` stores Haiku 5.5, Sonnet 5.5, Opus 5, or Opus 5.5.

One fold client receives the model, effort, and `max_tokens`. Haiku 5.5 fold starts at 16384 and effort `medium`. Sonnet 5.5 fold starts at 4096 and effort `high`. Opus 5 and Opus 5.5 folds start at 4096 and effort `medium`.

`HaikuRetry` repeats one Haiku call once at 24576 after `max_tokens`. A finished retry replaces the first result in the same row and columns. A second `max_tokens` stores `max_tokens` and sends no third call for that sentence. The next sentence, and the next genome, start again at 16384. Sonnet, Opus 5, and Opus 5.5 folds do not use that retry.

The client deadline stays 180 seconds. A Haiku sentence with no retry keeps the 210-second outer wait. A Haiku sentence that retries uses 390 seconds. A non-Haiku fold keeps 390 seconds. A Haiku fold uses 780 seconds.

## Consequences

A refused count still blocks the Opus 5.5 count. It no longer blocks the Haiku structure call. The fold gate is unchanged. The operator manual names the four command tokens, the Haiku 5.5 default, and the rejection error. This ADR does not change the constitution.
