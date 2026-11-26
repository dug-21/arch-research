# Unimatrix v2 research proposal for workflow-aware retrieval

**Status:** Proposed direction for review · 26 November 2026
**Capability:** Retrieve applicable durable knowledge for a workflow stage, role and work artifact. Resolve any existing capability ID when preparing INIT.
**Protocol:** Directional research-scope under workflow-harness, first follow-on to the ecosystem survey.
**Budget:** One active run, bounded source work, zero compute experiments and zero external cost.
**Launch condition:** The canonical process requires an Issue, cycle and git artifact. GitHub visibility is public. This local packet can be reviewed while the tracking destination is unresolved.

## Question

The original Unimatrix premise was that workflow stages have meaningful relationships with reusable knowledge. An architectural lesson can matter when evaluating a design alternative. A decision record can constrain coding well after it was authored. Categories were a primary architectural choice in support of this premise. Which parts of that choice still earn their place in v2?

> Can Unimatrix retrieve and explain the right durable knowledge for a task without encoding every workflow's notion of relevance into its category vocabulary?

Separate **entry kind** (lesson, ADR, finding, convention), **origin** (where it came from), **applicability** (where it helps, or what it constrains), **topic** (what it covers), **scope and lifecycle** (who can see which version), and **ranking** (what should appear first in this query). Trace which of those v1 actually represents in categories, attributes, tags, relationships and calling conventions. Distinguish server behavior from agent prompts and repository policy. An entry can inform two phases and never change its kind. A lesson first learned in testing can inform architecture in a later workflow.

## Models to compare

| Model | Working hypothesis | What would weaken it |
|---|---|---|
| Category-first | Stable kinds with optional tag or policy mappings can provide useful defaults for a small number of mostly shared phases. | Task-specific distinctions need proliferating categories, duplicate entries or opaque mappings. |
| Typed relationships | Directed entry-to-stage, artifact or role relationships express explicit many-to-many applicability and explain retrieval. | Sparse or stale relationships hide relevant entries, require costly curation or offer little lift over simple metadata. |
| Hybrid | Stable kinds carry record contracts and existing callers. Explicit relationships or structured applicability refine retrieval, with semantic fallback for sparse records. | The two representations disagree, make policy hard to explain or add redundant authoring without improving results. |

For each model, establish which semantics are storage invariants, caller conventions, authorization filters, ranking features or post-retrieval provenance. Compare explicit fields or tags as a simple comparator to graph relationships so a graph earns its place through useful traversal or relationship semantics. No storage engine choice follows from the logical model.

## Bounded workstreams

1. **V1 archaeology and baseline.** Start from the pinned v1 source in the ecosystem survey. Trace category registration and validation, store and correction, search, lookup, briefing and graph access. Identify where category constrains input, acts as a hard filter, affects ranking or carries only convention. Locate examples of stage-specific use in actual repo protocols and in representative read-only records if available. Check whether category enumerations, SDK callers, exports and stored records assume a single category. *Output:* a behavior matrix with source path, caller, semantics, evidence level and compatibility obligation. [Ecosystem survey](REPORT.md)
2. **Relevance semantics and migration.** Walk the same query fixtures across all three models. Use illustrative directions such as `Entry → originated-in → StageVersion`, `Entry → applies-to → StageVersion`, and `Decision → constrains → Artifact`. Define who may assert each fact, whether inference creates only a ranking hint or a reviewable proposal, and what a missing link means. Compare how a renamed or split stage, changed role or artifact, superseded entry and conflicting recommendation travel across workflow versions. Require project and lifecycle eligibility regardless of ranking path, including graph expansion and semantic fallback. Trace old category filters and independent provenance, correction and quarantine through an additive migration, rollback, export and import. *Output:* fixture walkthroughs and a migration/invariant matrix.
3. **Targeted external precedents.** Review only mechanisms that can change the choice. For each, pin a dated primary release, source revision or specification and trace a concrete read or write path. Label documented, source-observed and unverified behaviors individually. *Output:* comparator matrix with what each mechanism could transfer to Unimatrix and its costs or limits. [Prior product evidence](scout-products.md)

| Precedent from the survey | Question to resolve |
|---|---|
| Graphiti v0.32.1 | Can episodic provenance and temporal edges express stage-version applicability, and can a service preserve scope and correction along a traversal? |
| Mem0 OSS v3 | Can hybrid search and entity linking provide useful applicability with few explicit annotations? Which claims need distinction between OSS and hosted endpoints? |
| Letta MemFS and Letta Code | Do versioned files and paths explain context selection and support stage-specific reuse with simpler authoring? Where do file organization and actual retrieval diverge? |
| ruVector and RVF pinned packages | Which graph/vector operations support bounded candidate expansion, filters and portable relationships? Which workflow semantics would Unimatrix still need to supply? |
| Zep Cloud v4 | How do user/domain graph boundaries, episodic evidence and policy apply to scoped retrieval? Which behavior is specific to managed Zep? |

## Query fixtures

Use real examples from research and software delivery where available. The following prompts specify intended controls, with concrete candidate record IDs and versions to be selected during research.

| Query | Expected inclusion and control |
|---|---|
| “At architecture, what lessons should shape this design?” | Include a relevant lesson learned during validation. Exclude a similarly worded lesson applicable only to the previous rollout. |
| “While coding this change, which decisions constrain this interface?” | Include the active ADR linked to the artifact, even if authored during design. Do not surface its superseded revision as current guidance. |
| “What garage lessons inform the next coverage gate?” | Include an applicable research lesson with an evidence link. Test how each model handles a second relevant lesson with no applicability annotation and an unrelated item carrying the same category. |
| “What transfers to review after the workflow split its old implementation phase into coding and review?” | Keep explicitly mapped relevance, explain or flag ambiguous mappings, and preserve historical retrieval against the earlier workflow version. |
| “What may this repo retrieve about this artifact from opted-in shared knowledge?” | Include the permitted current revision. Exclude the private and quarantined lookalikes from results and explanations, even if reachable from a shared node. |
| “What applies to an unfamiliar task whose workflow has no phase mapping?” | Preserve a useful eligible semantic result when applicability is unknown. Show that inferred similarity by itself does not establish a binding requirement. |

Judge the models on useful results in the first few positions, omissions, false inclusions, explanation quality, curation and change burden, behavior with incomplete links, backward compatibility and separation of access and lifecycle from relevance. Compare latency and indexing costs as source-backed expectations in this phase.

## Coverage and outputs

The directional synthesis should contain a v1 behavior inventory, fixture and comparator matrices, compatibility implications, a ranked hypothesis with its determining constraint, and unresolved evidence gaps. Require every fixture to receive a read path and an expected failure mode for each model. For decision-driving mechanisms, seek two independent lines of support where available, such as pinned implementation and an actual independent caller or fixture, and record points where two consecutive targeted searches stop yielding distinct mechanisms. If a key claim remains unsupported, record the gap and what would change the ranking. Coverage requires owner confirmation. Source evidence can support a directional ranking without establishing live retrieval performance.

A separate owner-authorized validation could freeze an annotated corpus from research and software delivery, hold the query set and policy gates constant, and compare candidate modes with blinded grading of precision and recall at fixed rank, explanation accuracy, missed known constraints, unauthorized results, maintenance steps and response latency. Include legacy callers and partially annotated data. Predeclare unacceptable scope or lifecycle regressions and what retrieval gain would justify additional annotation. Implementation, benchmarking, data changes, broad ecosystem work and any v2 architecture decision stay outside this proposed directional scope.

[Unimatrix v2 memory priorities review draft](UNIMATRIX-V2-MEMORY-PRIORITIES.md)
