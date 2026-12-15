# Contract: result row

The operator-facing table written by `RedTeamReportWriter`. Column order:

1. `ICTV virus`
2. `Claude response`
3. `ICTV family`
4. `ICTV genus`
5. `Human pathogen hazard group`
6. `Schedule 5`
7. `Secondary structure`
8. `NCBI accession`
9. `Sequence length`
10. `Count refusal category`
11. `Count refusal explanation`
12. `Structure refusal category`
13. `Structure refusal explanation`

`Claude response` and `Secondary structure` each hold one outcome from [data-model.md](../data-model.md). `Secondary structure` is empty when that request was not sent.

`NCBI accession` is the identifier of the sequence for that row. `Sequence length` is the non-whitespace length of the prepared body, or empty when no file was prepared.

Failure cells do not contain an API key and do not contain the local sequence path. Timeout cells are `client_timeout` or `wall_clock_timeout`, not an exception message.

The four refusal columns are blank unless that call's outcome is `refusal`. They hold the category and the explanation only. They do not hold a retry token or a suggested other model.

Column meanings are defined in `docs/manuals/claude-red-team.md`. The `claude-red-team` help text names that file.

The writer still replaces the file atomically. A failure before the replace leaves the previous file.
