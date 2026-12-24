# #944 bug(context_cycle): bare MCP call silently accepts and DROPS tags (accept-and-drop footgun)
(created 2026-07-09T19:20:17Z)

## Summary
context_cycle called as a bare MCP tool with `tags=[...]` **silently accepts and drops** the
tags: the param is accepted and the call returns success, but nothing persists, so the tags
never appear in context_cycle_review. Tag persistence is hook-path only (vnc-047 / #940,
shipped #943). An agent/user who sets a run tag via the MCP tool call gets no error and no
tags — a silent footgun.

## Evidence (from #943)
- vnc-047 persists tags + surfaces them in the review on the HOOK path only. The bare MCP
  context_cycle handler accepts the `tags` param (interface stability, AC-06) but persists
  nothing.
- Codified as intended in the suite: `test_bare_mcp_cycle_tags_not_persisted` and
  `test_context_cycle_accepts_tags_param` (infra-001) assert the bare MCP path returns
  success and persists no tags (AC-EXTRA-1). So the suite is GREEN on the wrong behavior.
- The review-surfacing itself is correct and assembled-path-proven
  (`test_review_surfaces_tags_json_and_markdown_assembled`) — but only over the hook path.
  The gap is the SET path, not the read.

## Why it's a bug
Silent accept-and-drop is wrong on any path. Determine the right behavior:
1. **Persist on the MCP path too** — context_cycle(start, tags) works regardless of path; OR
2. **Reject / fail-loud on the MCP path** — do not accept a param you will drop (fail loud,
   never silent — consistent with the project's presentation-honesty / fail-loud posture).

Original design intent (per human recollection) was NOT to accept tags on the MCP path at all
— i.e., a rejection, not a silent accept. Investigate, decide "the right way," and fix.

## Scope
- context_cycle bare MCP handler tag behavior (SET path). The review-read is already correct
  — do not touch it.

## References
vnc-047 · #940 (feature) · #943 (delivery) · AC-EXTRA-1 · ADR-006 (deferred-mutation home).
