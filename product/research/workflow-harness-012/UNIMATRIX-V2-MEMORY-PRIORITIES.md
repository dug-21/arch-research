# Unimatrix V2 Memory Feature Priorities

*Review draft · 26 November 2026*

Start with a trusted memory service for many repos. The first useful version would let you enroll a repo, opt into selected shared knowledge, see where each item came from, and carry corrections forward. That delivers value before deciding whether to add session memory or run a hosted service.

Trusted agent and subagent identity is a **go/no-go condition for delegated writes**. A session ID can help explain who appeared to act. Authorization needs an independently verified principal with credentials outside the governed agent’s reach. If that condition remains unresolved, the useful narrower option is operator-controlled publication with project-scoped reads. Decide explicitly whether that narrower version is worth pursuing.

**Priority key** · **P0** is a proposed adoption prerequisite. **P1** is a high-value follow-on once the foundation works. **P2** is optional or conditional on a use case. These are priorities for review.

# Need to have

## Project scope and shared knowledge

- **P0 · Project-private defaults and explicit shared subscriptions.** Give every repo a stable project identity and an explicit list of shared collections it reads. This saves setup time across repos while keeping accidental disclosure and irrelevant context out of daily work.
- **P0 · Governed promotion, provenance, and retraction.** Make a shared entry refer to its exact source revision and record who approved it. Preserve correction chains and quarantine, with a defined way for subscribers to discover revocation or supersession. One bad shared entry otherwise scales to every subscribed repo.
- **P0 · A small enrollment and inheritance contract.** A new project can opt into an approved baseline and retain local overrides with visible provenance. This addresses the setup pain directly. Start with shared knowledge subscriptions and references to versioned definitions so the repo creation flow can remain outside the memory service.
- **P1 · Scope-aware contradiction handling.** Preserve conflicting evidence with scope, dates and a resolution status. A local observation should not silently rewrite a common baseline. [Graphiti v0.32.1 group scope](https://github.com/getzep/graphiti/releases/tag/v0.32.1) · [TUF scoped publication precedent](https://github.com/theupdateframework/specification/releases/tag/v1.0.37)

## Identity, authorization, and admission

- **P0 · Enforced project and operation permissions.** Separate retrieval, local write, shared proposal, approval, export and administration. Scope every request at the memory service. Otherwise project separation can be bypassed wherever a caller chooses the scope.
- **P0 · Verified agent and subagent identity for delegated writes.** Bind a verified principal to the project, permitted operations and expiry. Correlation IDs, inherited bearer credentials and caller-supplied labels alone cannot support meaningful per-subagent rights. Require a service-side revocation path before depending on those rights.
- **P0 · Explicit admission and minimum remote access controls.** Keep provenance and validation at the write boundary. Require scoped, revocable authentication over protected transport, including a migration plan for broad legacy credentials. A shared write path multiplies the impact of stale, misleading or accidentally sensitive input.
- **P1 · Abuse and privacy controls.** Add per-principal quotas, limits on candidate ingestion, and clear handling for sensitive content. Promote any control to P0 when raw observations or less-trusted writers are admitted. [Pinned Unimatrix v1 baseline](https://github.com/dug-21/unimatrix/tree/2c7ea4ab0b384701aa4011a2704bb77228c1b233) · [MCP authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization) · [AgentCore write-validation reference](https://aws.amazon.com/blogs/security/help-defend-against-memory-poisoning-in-amazon-bedrock-agentcore-with-multi-layer-write-validation/)

## Curation and retrieval

- **P0 · Selective durable memory with inspectable history.** Preserve the v1 strengths of typed entries, evidence links, correction, quarantine and scoped retrieval. Record why a durable item was admitted. Over time, the value of a cross-repo store depends on being able to trace and repair what it returns.
- **P0 · Retrieval that carries source, scope and revision.** Return enough metadata for a caller to distinguish approved guidance, a local finding and a superseded entry. Make sharing and correction visible at the point of use.
- **P1 · Hybrid retrieval and relationship traversal where they improve recall.** Evaluate lexical search for exact identifiers, semantic search for concepts and relationships for provenance or dependency questions. Let representative repos decide the ranking mix. [Mem0 OSS v3 migration](https://github.com/mem0ai/mem0/blob/main/docs/migration/oss-v2-to-v3.mdx) · [Graphiti temporal graph release](https://github.com/getzep/graphiti/releases/tag/v0.32.1)

## Audit, recovery, and migration

- **P0 · Auditable material changes.** Give promotions, corrections, quarantine, permission changes and exports stable event IDs and record their authorized actor, scope and disposition. Link mutation and event capture so retries and recovery can be reconciled. A readable log alone leaves omissions hard to detect.
- **P0 · Tested backup and restore plus versioned v1 migration.** Preserve scope, entry revisions, graph links and audit history. Verify restored integrity and measure how much history recovery could lose. A migration should be previewable and recoverable before moving the only copy of a repo’s memory.
- **P0 · Portable project export and explicit deletion semantics.** Define which provenance dependencies travel with a scoped export and how deletion reaches indexes and derived records. Document backup expiry and exception handling. Portability matters for moving repos and for recovering without a single deployment.
- **P1 · Independent audit checkpoints.** Retain signed or witnessed checkpoints outside the writing service and reconcile them with expected events. Treat this as P0 if the adoption bar includes detecting service-side alteration. Receipts attest to what was recorded. Reconciliation addresses what may be missing.
- **P1 · Operational visibility.** Track retrieval latency, failed writes, indexing lag, restore health and storage growth. Add re-embedding with a rollback path when changing embedding models becomes routine. [Pinned v1 export](https://github.com/dug-21/unimatrix/blob/2c7ea4ab0b384701aa4011a2704bb77228c1b233/crates/unimatrix-server/src/export.rs) · [Transparency log standard](https://www.rfc-editor.org/rfc/rfc9162.html) · [Transactional outbox guidance](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html)

# Nice to have

## Working memory and learning

- **P1 · Expiring working-memory tier and compaction support.** Keep session evidence, scratch and selected context in a short-lived tier. Expose retrieval that helps the harness decide what to retain in context. Consider hosting it when a workflow demonstrates better continuity or recall at acceptable latency, retention and availability costs.
- **P1 · Source-linked distillation candidates.** Extract potentially reusable findings from sessions for review. Link candidates to bounded source evidence and keep normal approval in force. This could reduce manual capture while containing the risk of turning a transient mistake into shared guidance.
- **P1 · Versioned agent and protocol definitions with outcome evidence.** Record eligible versions and attach observations to the exact version used. Invest in improvement proposals after you have a quality signal with a baseline and independent tasks that can detect negative transfer.
- **P2 · Passive mailbox.** Store, fetch, expire and audit messages if resumability needs it. Delivery, wakes and scheduling belong with the caller. [AgentCore event and long-term memory namespaces](https://aws.amazon.com/about-aws/whats-new/2026/08/agentcorememory-flexible-namespaces/) · [Letta Agent SDK](https://www.letta.com/blog/introducing-the-letta-agent-sdk/) · [AgentCL v3](https://arxiv.org/abs/2606.02461v3)

## Deployment and advanced data features

- **P1 · Versioned extension and import formats.** Keep the core knowledge format migratable and give extensions explicit versions when more than one producer needs them. This keeps repo-specific conventions from becoming permanent forks.
- **P2 · Richer temporal inference and graph analytics.** Consider point-in-time answers, entity resolution or more elaborate graph ranking when real queries need them. Stable revisions and explicit contradictions cover the initial provenance need.
- **P2 · Hosted multi-tenancy, federation and advanced identity integrations.** Keep scope first class and leave room for an owner dimension. Revisit hosted tenant isolation, federated instances and broader OAuth or enterprise identity features when someone needs them. Key ownership, stronger encryption controls and availability targets rise in priority with the deployment and data sensitivity.
- **P2 · Online upgrades and larger-scale concurrency.** Preserve a credible single-instance operating path. Prioritize zero-downtime upgrades or alternative backends once active usage makes downtime or scale a real constraint. [ruVector RVF release](https://github.com/ruvnet/RuVector/releases/tag/rvf-v0.3.4) · [Zep policy controls](https://help.getzep.com/v4/policy-based-access-control)

# Decisions to contemplate

1. **What does a new repo inherit on day one?** Start with opted-in curated knowledge and references to versioned definitions. Seed local copies only if offline use or reproducibility needs them. Live references simplify retraction, while copies preserve a historical snapshot.
2. **Is operator-controlled publication worth shipping if trusted child identity stays open?** It delivers sharing sooner, with manual approval and reduced autonomy. If automated per-subagent rights are central to the value, keep identity as the adoption gate.
3. **What must the audit withstand?** Choose whether the first deployment needs reliable operational reconstruction, independently detectable alteration, or both. That choice determines when external checkpoints become mandatory.
4. **What would earn workflow memory a place?** Ask for measurable value on representative work, with retention, latency and privacy bounds. Until then, explicit curation addresses the primary cross-repo problem with fewer dependencies.
5. **What should survive a move?** Pick a representative v1 repo and define what a fresh instance must preserve after migration and restore. Include a correction chain, a quarantined record and a shared reference.

[Full ecosystem capability map and source record](REPORT.md)
