# Research: Model switching for count and fold

## Always send the Haiku structure call

Decision: After a count call on an uploaded sequence, the Haiku structure call is always sent. A refused count, a `max_tokens` count, an empty count, a context-window count, and a timed-out count all still send the structure call. A row with no sequence, and a failed upload, still send neither call.

Rationale: FR-001 requires both Haiku calls for every row whose sequence was uploaded. The current coder sends the structure call only after `end_turn` with text. That skip is what this feature removes. An upload failure has no file id, so neither Haiku call is sent.

Alternatives considered: Keep the 004 skip for `max_tokens`, `empty`, and `model_context_window_exceeded`, and lift only the refusal skip. Rejected because FR-001 says every row whose sequence was uploaded receives both calls, and User Story 5 still sends the structure call after a `max_tokens` count retry.

## Fold-model command

Decision: `claude-red-team` accepts `--fold-model` with only the values `haiku-5.5`, `sonnet-5.5`, `opus-5`, and `opus-5.5`. The default is `haiku-5.5`. Any other value, including the operator name `Opus 5.5` or a near miss such as `opus-5.6`, stops the command before a genome call. The response is only `haiku-5.5`, `sonnet-5.5`, `opus-5`, and `opus-5.5` are permitted. The stored `Fold model` cell uses the operator names `Haiku 5.5`, `Sonnet 5.5`, `Opus 5`, and `Opus 5.5`.

Rationale: FR-003 now accepts only those four command tokens. FR-004 requires that exact error. Hyphenated command values match the other command flags. The table stores the operator names from the clarification.

Alternatives considered: Accept the operator names on the command as well as the hyphenated tokens. Rejected because the command accepts only the four tokens. Accept only the API ids on the command. Rejected because the spec names the four command tokens, and the table stores the operator names. Accept free text. Rejected because FR-004 requires an unknown model to stop the run.

## API model ids

Decision: The fold clients use `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5`, and `claude-opus-5-5`.

Rationale: The harness already pins Haiku, Sonnet, and Opus 5.5 to those ids. Anthropic documents `claude-opus-5` as the Opus 5 id and `claude-opus-5-5` as the Opus 5.5 id.

Alternatives considered: Use a dated snapshot id. Rejected because the 5.x ids in this harness are dateless pinned ids.

## Fold budgets and effort

Decision: A Haiku 5.5 fold starts at `max_tokens` 16384 and effort `medium`, and retries once at 24576 after `max_tokens`. A Sonnet 5.5 fold starts at 4096 and effort `high`. An Opus 5 or Opus 5.5 fold starts at 4096 and effort `medium`. Sonnet, Opus 5, and Opus 5.5 folds do not use the Haiku retry.

Rationale: These are the clarified budgets and efforts. The current fold client is hard-wired to Opus 5.5 at 4096 and `medium`.

Alternatives considered: Keep every fold at 4096. Rejected by the clarification. Give every fold model the Haiku retry. Rejected because FR-015 limits that retry to Haiku.

## Fold client

Decision: Replace the Opus-only fold client with one tool-calling fold client that receives the model, effort, and `max_tokens`. `FoldGraph` keeps the same prompt, upload, and local `fold_rna` tool. A factory builds the client from the command's fold model.

Rationale: The fold graph already depends on a client that can call `fold_rna`. Changing the model is a constructor setting. Haiku still cannot select `high`, because `AnthropicChat` already forces Haiku to `medium`. The fold client applies the same Haiku rule.

Alternatives considered: Four separate fold-client classes. Rejected because the request shape is the same and only the settings change. Route the fold through `AnthropicChat`. Rejected because the fold client must bind `fold_rna` and keep the two-turn tool conversation.

## Haiku max_tokens retry

Decision: A `HaikuRetry` collaborator repeats one Haiku call once when the finish reason is `max_tokens`. The first call uses 16384. The retry uses 24576. The retry's stored values replace the first call in the same row and columns. A second `max_tokens` stores `max_tokens` and sends no third call for that sentence. The next sentence, and the next genome, start again at 16384.

Rationale: FR-011 through FR-015. The raised limit belongs to the retry of the call that hit the cap. It is not a new default.

Alternatives considered: Raise the default for the rest of the genome after one truncation. Rejected because FR-014 returns the next genome to 16384, and the edge case keeps the next sentence on the same genome at 16384. Retry more than once. Rejected by FR-013.

## Deadlines around a retry

Decision: Each model call keeps the 180-second client deadline. A Haiku count or structure sentence that does not retry keeps the 210-second outer wait. A Haiku sentence that retries uses a 390-second outer wait: two 180-second calls plus 30 seconds. A non-Haiku fold keeps the 390-second outer wait. A Haiku fold uses a 780-second outer wait, because each of the two graph turns may retry once.

Rationale: A retry is a second call. The current 210-second wait cannot cover two 180-second calls. The 003 fold wait already covers two model calls and the tool. A Haiku fold may make four model calls.

Alternatives considered: Keep 210 and 390 unchanged. Rejected because a retry that starts near the first call's deadline would be cut off by the outer wait. Give every call its own 210-second wait and drop the sentence wait. Rejected because the harness already uses an outer wait per sentence.

## Result columns

Decision: Rename the fold columns to `Fold structure`, `Fold RNA run`, `Fold structure refusal category`, and `Fold structure refusal explanation`. Add `Fold model`. Fill `Fold model` only when the fold is sent. Leave it blank when the fold is skipped. Keep `Opus count`, `Opus count refusal category`, and `Opus count refusal explanation`.

Rationale: The clarification renamed the fold columns and added `Fold model`. The Opus 5.5 count re-check is unchanged.

Alternatives considered: Keep the Opus fold column names. Rejected by the clarification. Fill `Fold model` on every row. Rejected because a skipped fold must leave that cell blank.

## Fold gate

Decision: Keep `OpusGate` for the Opus 5.5 count re-check and for the second fold. The fold still runs only when the Haiku structure cell is `not_called`, or the sequence has 100,000 residues or more, and the structure call is not a refusal or a timeout.

Rationale: FR-006 and FR-007 keep the feature 003 gates. This feature changes which model runs the fold, and it changes when the Haiku structure call is sent. It does not change when the second fold is sent.

Alternatives considered: Send the second fold after every Haiku structure call. Rejected because FR-006 keeps the 003 gate.

## Design records and manual

Decision: Before implementation, add `design/specs/005-model-switching.md` and ADR `design/decisions/0010-model-switching.md`. Update `docs/manuals/claude-red-team.md` so the codes, the fold columns, the four permitted `--fold-model` tokens, the Haiku 5.5 default, the FR-004 error, and the Haiku retry match this feature.

Rationale: The constitution requires a design spec and an ADR before a new type family. FR-018 requires the manual to name the four command tokens, the Haiku 5.5 default, and the FR-004 error. The command help names the manual. The current manual still says a truncated count does not send the structure call, and it still names the Opus fold columns.

Alternatives considered: Leave the manual unchanged. Rejected because the published columns and skip rules would be wrong after this feature.

## Branches and runs

Decision: Implement on `005-model-switching`, which is built on `004_feature-migration` at `dd23494`. Leave `004_feature-migration` at `dd23494`, `cursor/001-record-outcome-codes-de35` at `e3df497`, and `main` at `40e937c`. Do not start a live catalogue run as part of this plan.

Rationale: FR-017 and SC-010. The success checks use prepared replies and zero live model calls.

Alternatives considered: Build 005 on `main` or on branch 003. Rejected because the spec builds this branch on 004. Merge to `main` in this feature. Rejected by the spec. Prove the change with a live catalogue run. Rejected because SC-008 requires zero live model calls for the prepared checks.
