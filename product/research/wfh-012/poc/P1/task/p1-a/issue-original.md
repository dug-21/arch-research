# #1003 bug(audit): audit_log.event_id UNIQUE-constraint failures recurring under hook bursts (regression of #584/#587/#633; harness-agnostic)
(created 2026-09-17T14:29:25Z)

## Summary

`audit_fire_and_forget` repeatedly fails with **`UNIQUE constraint failed: audit_log.event_id` (SQLite code 1555)** under normal hook-event load. This regressed after being fixed three times (#584, #587, #633) and there is currently **no open issue** tracking it. **Not provider-specific** — it hits ordinary Claude Code sessions, not just OpenCode.

## Evidence (project store 0d62f3bf1bf46a0a `unimatrix.log`)

- **311 occurrences** of `UNIQUE constraint failed: audit_log.event_id`.
- Earliest in this log: **2026-08-02**; still occurring **2026-09-17**.
- Recent bursts at `12:59:29–41` and `13:03:52` are from the **Claude** session — they precede the OpenCode session registering at `14:23:17`. OpenCode then reproduced the same failures at `14:23:36`. So the defect is **harness-agnostic**; OpenCode's rapid PreToolUse burst just makes it easy to reproduce.
- Signature: `WARN unimatrix_server::server: audit_fire_and_forget: write failed error=audit error: database error: (code: 1555) UNIQUE constraint failed: audit_log.event_id`.

## Regression context

Previously fixed and closed:
- #584 — `event_id` UNIQUE via counter read+write races in WAL mode
- #587 — persisted after #586 due to counter name mismatch (`next_audit_event_id` vs `next_audit_id`)
- #633 — `event_id` collisions after export/import (events silently dropped)

The current failures look like the #584-class **counter read+write race** resurfacing under concurrent hook bursts (multiple events sharing a millisecond → same generated `event_id`).

## Impact

`audit_fire_and_forget` swallows the error, so hook events still land in `observations`; but the corresponding **`audit_log` rows are silently dropped** — an audit-integrity gap (the exact silent-drop failure mode #633 called out). At 311 drops in one project log, the audit trail is materially incomplete.

## Suggested investigation

Reproduce with a burst of ≥5 hook events in the same millisecond against a fresh store; inspect the `event_id` generation path (counter allocation under WAL concurrency) for a read-modify-write race, and confirm allocation is atomic (e.g. single `UPDATE … RETURNING` or transaction-guarded).

## References
- Surfaced during #999 OpenCode dogfood but reproduced on Claude sessions. Regression of #584 / #587 / #633.

