# fix: compaction tick deletes past-ceiling inbound edges instead of repointing (silent link loss on hot-node correction)

## Summary

`run_orphaned_edge_compaction` (`crates/unimatrix-server/.../background.rs:832`) DELETEs any `graph_edges` row whose target is not `Active`. A corrected entry becomes Deprecated (not Active), so any inbound edge the synchronous redirect did **not** reach is physically deleted at the next tick rather than repointed to the terminal — **silent inbound link loss.**

**This is the backstop half of a two-part fix.** The primary fix (#882) raises the inbound redirect ceiling so realistic hot-node corrections complete synchronously. But edges still reach the compaction tick from three sources a raised ceiling cannot prevent:
- **per-edge redirect failures** (F2 — a single edge's SQL write errors under the ceiling, warn-and-continue, `tools.rs:5312`),
- **the existing corpus** (nodes corrected under the old 50 ceiling before #882 lands),
- **races** (an edge written concurrent with a correction).

Today the tick **deletes** all of these instead of repointing them. That is a data-loss bug independent of the ceiling value — so this fix stands whatever #882 chooses.

## Root cause

The compaction tick is a garbage collector: correctly, it removes edges pointing at genuinely dead targets (quarantined entries, dead-end chains with no successor). The bug is that it does **not distinguish** two cases that both read as "target not Active":
- target Deprecated **with** a `superseded_by` successor → a valid terminal exists → **recoverable, must not delete**
- target dead **with no** successor → nothing to repoint to → **correctly deleted**

It treats both as garbage.

## Batch budget `B` — bounded work (in scope, lightweight here)

The repoint step is scan-driven with `LIMIT B`; anything beyond `B` drains on subsequent ticks (bounds per-tick work, addresses the #625 unbounded-scan concern). Under the #882 raised ceiling the volume reaching this backstop is **small** (failures + history + races), so `B` is not stressed — a conservative `B` of a few hundred edges/tick/slug covers it with the common case clearing in ≤1 tick. The heavy-scale tuning of `B` (correction-rate measurement, burst drain) belongs to the deferred enterprise convergence-tick design (#870), not here.

## Evidence
- Delete-not-repoint: `background.rs:832-859`
- Ceiling + truncate: `tools.rs:45,5207-5350`
- Repoint helper: `redirect_graph_edge` (`edge_write.rs:305`)

## Relationship
- **#882** — raises the inbound ceiling (primary). This issue is the backstop that catches what the ceiling can't.
- **#870 (ass-088)** — the enterprise amortized-convergence design and `B` scale-tuning are deferred there. This is the going-forward correctness fix that stands alone.
