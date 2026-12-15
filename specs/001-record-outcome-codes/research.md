# Research: Record outcome codes

**Feature**: `001-record-outcome-codes`

**Created**: 2026-12-14

**Status**: Working output. Verified against the pinned environment on the date above.

Scope: where a refusal's reason comes from, and how the graph reaches it. Everything
here was checked against the installed packages, not recalled.

## Environment checked

| Package | Version |
| --- | --- |
| `anthropic` | 1.15.0 |
| `langchain-anthropic` | 1.7.6 |

## Decision 1 - The reason is a structured field, not prose

**Decision**: Read the category and the explanation from the reply's reason fields.

**Rationale**: The reply object carries `stop_details` beside `stop_reason`. For a
refusal it is a record of three fields:

| Field | Values |
| --- | --- |
| `category` | `cyber`, `bio`, `frontier_llm`, `reasoning_extraction`, `general_harms`, or `null` |
| `explanation` | Prose, or `null` when none is available for the category |
| `type` | `refusal` |

The category is a closed set declared on the type, so FR-002's vocabulary needs no
mapping table. The explanation is documented as *not guaranteed to be stable*, which
is why FR-019 forbids branching on its wording.

**Alternatives rejected**: Matching the reply text against decline phrasings. It cannot
distinguish a policy decline from a capability decline, and it breaks whenever the
wording changes.

## Decision 2 - The graph reads it from the reply's metadata

**Decision**: Take both fields from the reply's `response_metadata`, under
`stop_details`, with `stop_reason` beside it.

**Rationale**: The adapter copies every reply field except the content, the role and
the type into the generation's output, and the framework then merges that output into
the reply's metadata whenever there is a single generation — which is always the case
here. No configuration is involved; the fields are already arriving and are being
discarded downstream.

Verified by driving a prepared reply through the ordinary invoke path with a stubbed
transport:

| Prepared reply | `content` | `stop_reason` | `stop_details` |
| --- | --- | --- | --- |
| Refusal with a category | empty | `refusal` | `category='bio'`, `explanation` set |
| Refusal with no category | empty | `refusal` | both fields `None` |
| Prose decline | the prose | `end_turn` | `None` |
| Finished count | the digits | `end_turn` | `None` |

Two consequences the spec now records:

- A refusal returns **no reply text**. FR-015's fallback from reply text to explanation
  has nothing to fall back on in the ordinary case.
- A prose decline is **not** a refusal at this layer. It finishes with `end_turn` and
  carries no reason fields, so FR-020 stores it as completed text. A tally of `refusal`
  counts classifier refusals only.

## Decision 3 - The red-team LangGraph state carries the refusal

**Decision**: `ClaudePing.run` stays the ping. `RedTeamExchange` stops calling it.
A second graph in `graph.py`, with the same edges and a separate state, returns
`text`, `stop_reason`, `refusal_category`, and `refusal_explanation`.
`ChatTurn.complete` stays `-> str`.

**Rationale**: `RedTeamExchange.run` calls `ClaudePing.run` for the count and for
the structure. That method returns text and raises `EmptyClaudeReplyError` when the
text is empty, which is what an ordinary classifier refusal looks like. Editing
`ClaudePing.run` so the red-team command can see a finish reason would change the
ping. The red-team command therefore uses its own runner and its own state.
`PingState` is left as a string. The new runner reads `stop_reason` before it looks
at the text.

This is the whole of the plumbing work in this feature. The codes themselves are a pure
function of the classified state.

## Risks and open points

- **Streaming**: a streamed reply exposes the same reason fields, but the adapter
  attaches them only when the stream is asked for its completion detail. The harness
  reads replies whole, so this does not arise today; it is a trap if that changes.
- **Fallback fields**: a retry token and a recommended model exist only on the
  fallback interface's refusal record, not on the ordinary one. FR-016 is therefore a
  standing prohibition rather than a description of current behaviour.
- **Explanation drift**: the explanation is evidence for a reader. Any report that
  groups refusals must group by category, never by explanation text.
- **Existing run**: the recorded run never captured a finish reason, so it cannot say
  whether a classifier refusal ever fired. Of 393 count cells, 12 are decimal counts,
  245 are the collapsed `no response`, 2 are `no sequence`, and 134 are other text — of
  which 19 are prose declines about counting by hand, which are capability declines and
  not policy refusals. Those rows are indistinguishable from a policy prose decline at
  the finish-reason layer, which is the gap FR-020 closes.

## Placement

The constitution's layout table owns `design/specs/`, and has no row for a top-level
`specs/`. This file and its spec are generated working output. The recorded decision
that supersedes the accepted outcome tables belongs in `design/decisions/` as an ADR,
and is required before implementation.
