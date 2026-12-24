# #972 fix(vector): startup count-consistency check — detect populated vectors-table vs empty hnsw index after DB copy, trigger heal (portability)
(created 2026-08-02T20:05:59Z)

## Summary
Copying a Unimatrix deployment by moving only the DB (and config) leaves the persisted HNSW vector index out of sync with the store, and **the system does not detect it** — retrieval silently degrades and the existing heal never fires.

## Reproduction (observed)
1. Copied `unimatrix.db` and `config.toml` from machine A to machine B (the HNSW index files were **not** copied).
2. Launched Unimatrix at the new location, expecting the HNSW vectors to be rebuilt there.
3. They were **not** rebuilt. The `vectors` table in the DB was populated (copied with the DB), but the on-disk HNSW index held **zero** vectors. Every existence/error check passed, so nothing triggered a rebuild.
4. Only after **manually deleting rows from the `vectors` table** did the system self-heal and re-embed.

## Root cause
The heal pass keys off the DB `vectors` table as the source of truth for "what should be indexed." When the DB (including a fully-populated `vectors` table) is copied but the HNSW index files are not, the table says "N vectors exist" while the physical index has 0. The heal compares expected-vs-recorded (both from the DB) and sees no gap — so it does nothing. Deleting the table rows is what forced the mismatch it could see.

The healing machinery already exists (capped maintenance heal pass, `services/status.rs` Sub-case B). **The detection is what's missing** — nothing compares the *actual loaded HNSW index count* against the DB's recorded count.

## Scope
- On per-slug boot, compare the **actual persisted/loaded HNSW vector count** against the DB `vectors`-table count (the recorded truth).
- On mismatch (index under-count — including the empty-index-but-populated-table case above), mark the index degraded and enqueue the **existing** capped heal pass to repopulate. No new healing logic.
- Cheap check: two counts, no re-embed at check time. Reuse the existing heal for actual repopulation.

## Out of scope
- Eager full boot-time rebuild (#827 — the missing/torn-dir case).
- Atomic dump-flip hardening (#828).
- Any new re-embedding path — reuse the capped heal.

## Definition of done
After copying **only** `unimatrix.db` + `config.toml` to a fresh location (no HNSW index files) and starting the server, the slug detects that the recorded `vectors` count exceeds the actual index count on startup and retrieval returns correct results (index repopulated via the existing heal) — **without** manually deleting `vectors`-table rows, and not merely a logged warning.

## Vision alignment
`goal:personal-cloud` — "backup = volume snapshot; recovery = restore + restart" and moving a deployment must not silently break retrieval. Advances the reliability nfr (N7 — a degraded index never silently serves wrong) and hardens BACKUP-RESTORE portability. Relates to #827, #828.
