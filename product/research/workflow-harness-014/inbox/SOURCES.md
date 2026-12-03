# workflow-harness-014 inbox — Collective vision sources

Owner-authored vision material, produced outside this repo and dropped here on 2026-12-03.
**Owner-approved** as the current statement of the Collective vision (owner was directly involved).
These are input sources for theme `workflow-harness`, not garage findings. Nothing here is graded.

| File | What it is | Dated |
|---|---|---|
| `collective-vision-handoff-2026-12.md` | Handoff for a fresh agent: principles, repo state, history, open questions | 2026-12-03 |
| `collective-prfaq-v0.7-2026-12.md` | PRFAQ v0.7: product, command structure, trust model, v1 ship criteria, build order | 2026-12-03 |
| `collective-architecture-v1-2026-12.md` | v1 component architecture, NFR-1..4, trust zones, post-v1 direction | 2026-12-02 (states it is the companion to PRFAQ **v0.6**) |

## Referenced but not supplied

The handoff points to these; they are not in this repo:

- `collective-architecture-v1.drawio` (v1 component diagram)
- `jurati-authz-spec-2026-07.md`
- `jurati-harness-design-2026-07.md`
- `workflow-derived-authz-priorart-2026-07.md`
- `agentic-dev-platform-research-2026-07.md`

## Scope boundary (owner decision, 2026-12-03)

The garage runs **one** POC for the Collective: a shell-script proof of the signed headless loop on this
repo (`workflow-harness-015`). Everything beyond it (host runner, Rust daemon, standing orders,
`rule`/`escalate`, Jurati) is POC and delivery work for the `collective`/`vinculum` repository.
