# smb-001 — A 90-day security plan for a recognizable SMB

**Status:** researching (owner approved scope; [confidence-fit review](https://github.com/dug-21/arch-research/issues/110#issuecomment-8194682801))  
**Goal(s):** #602 (supersedes #582) — direct the provider's 90-day security priorities  
**Capability target:** #603 (supersedes #583) — specify provider work and client acceptance criteria (`grade:missing`; Advances #602)  
**Confidence-required:** directional  
**Phase / area:** tech-discovery / SMB security planning  
**Cycle topic / Issue:** `smb-001` / [#110](https://github.com/dug-21/arch-research/issues/110)  
**Evidence cutoff:** December 29, 2026

## Owner-approved scope

Decision: What should a 50-person SMB with a brand well known in security circles, cloud email, outsourced IT, and no dedicated security team change in the next 90 days?

Compare June 2025 with December 2026. Examine payment fraud, account takeover and recovery, after-hours response, and misuse of the trusted brand against customers—including false security advisories that require no company compromise. Compare exposure with a similarly sized, less recognizable firm where evidence permits.

Distinguish attempted attacks from successful incidents, losses, and time to respond. Separate documented AI involvement from inference. Where the evidence cannot establish a change over 18 months, say so.

Output: A one-page do now / next 30 days / by day 90 plan. For each priority, name the owner, cost and effort, supporting evidence, and a practical verification check. Identify which actions have become more urgent, which were already overdue, and what spending can wait. Follow the normal research and synthesis gates; directional findings do not advance proof grades.

## The question

Use June 2025 as the baseline and December 2026 through the cutoff as the decision point. A change in reported attempts need not change the order in which a small team should act.

> Which actions deserve the firm's limited staff time and budget over the next 90 days, and what evidence, if any, has changed their priority since June 2025?

## Why it matters

The firm can outsource IT but still owns payment decisions and customer communications. The plan must identify who can act when the usual approver or IT contact is unavailable, including when customers face harm while the firm's own accounts remain secure.

## Known constraints & prior art

- Assume only the approved operating profile. Existing controls, provider contract hours, staffing availability and budget are unknown; make a recommendation conditional where one of these changes its rank.
- The curator's technology-library review found #205 (workload credentials) and #407 (audit receipts). Neither directly addresses the decision: workload credentials do not cover employee account recovery, and a transaction receipt does not establish that a payment instruction was authorized. Do not count either as evidence of control effectiveness here.

## Bounded investigation (workstreams)

- **W1 — Payment fraud.** Where can staff interrupt a fraudulent change of payee or payment instruction, and how quickly can finance act if money has moved? *Output:* Rank payment authorization, independent payee verification and bank escalation options; distinguish requests received, transfers made, gross loss and funds recovered.
- **W2 — Account takeover and recovery.** What can the firm and its IT provider do to prevent, contain and recover from loss of a cloud email account, including an administrator's account? *Output:* Rank identity and recovery controls; identify who has authority and access to restore service. Distinguish sign-in attempts, confirmed takeovers and time to regain trusted access.
- **W3 — After-hours response.** Who receives an alert, who can authorize containment and who takes over if the first contact does not answer? *Output:* Compare feasible staff/provider coverage arrangements, naming handoffs, costs and a verification check; distinguish time to acknowledge from time to contain or restore.
- **W4 — Customer-facing brand abuse.** How should customers verify an advisory and report impersonation, including a false security advisory sent without company compromise? *Output:* Rank trusted publication, customer reporting, warning and takedown options; separate sightings and reach from verified customer harm and time to warn.

**Evidence rules for all four:** Compare with a similarly sized, less recognizable firm where evidence permits; record how recognition was measured and whether business or reporting differences could explain the result. Identify the observed population, denominator, observation period and publication date. Keep attempts, confirmed incidents, losses and response intervals separate. Label AI involvement as documented, inferred or unknown, with the basis for attribution. Distinguish guidance or reported outcomes from demonstrated results. If the two periods or cohorts are not comparable, report the gap rather than estimating a trend or brand premium.

## Expected output (FINDINGS.md)

1. Four cited workstream findings (`findings-W1.md` through `findings-W4.md`) giving the best-supported options, the constraint that determines their rank, and gaps in the time, cohort and AI evidence.
2. A one-page decision plan in `REPORT.md`: **do now / next 30 days / by day 90**. For each priority give an accountable role, cost estimate with assumptions, staff effort, evidence and a practical pass/fail check. Distinguish newly urgent actions from overdue basics and identify spending that can wait.
3. Identify any material uncertainty that could reverse the ranking and specify a bounded follow-on validation question if needed.

## Proof bar

Directional, structure only. Findings support a position; newly identified technologies can be recorded as `claimed`. Neither citations nor proposed verification checks advance proof grades. Any demonstration needed for a stronger claim belongs in a separate validated scope.

## Explicitly out of scope

No live testing, incident response execution, procurement or provider deployment. No general SMB threat inventory, enterprise security architecture or separate AI workstream. Brand exposure concerns harm to customers, not a general brand valuation. Do not infer firm-specific attack rates or losses from broader survey totals.

## Coverage / done call

For **each workstream**, require **K = 2** consecutive searches using distinct queries or source families that yield no new relevant control option, and **N = 2** independent findings supporting the leading recommendation. A summary of the same underlying dataset is not independent. Log the searches and supporting findings; corroboration of a control does not establish an 18-month change, a cohort difference or AI attribution. Record those gaps explicitly.

The leader proposes sufficiency; the human confirms coverage before synthesis. If a workstream misses K or N, identify the shortfall and rework under the normal gate (at most two rounds; otherwise scope failure). The one-page plan goes to the owner for synthesis review.

## Extension — 2026-12-29: directing and verifying the outsourced IT provider

**Revised decision for the same 90 days:** What should a small outsourced IT provider do for this 50-person client, whose name is recognized globally in security circles? What instructions should the client give, which decisions must it retain, and what evidence should it require before accepting the work? The client has considerable influence over provider priorities. It can use that influence to request changes to the service agreement; it does not establish what either party is currently staffed, authorized or paid to do. Global recognition does not establish global staffing.

Use the following partitions for the revised decision. The original comparison periods, evidence cutoff, evidence rules and directional proof bar still apply.

| Partition | Provider work and client direction | Proposed client acceptance check |
|---|---|---|
| **W1 — Payment fraud** | Compare provider options for routing suspicious payment messages to finance, preserving records and containing a compromised mailbox. Finance sets verification rules, approves payee changes and transfers, and names a bank liaison and alternate. Identify who can reach them across time zones and what happens after the bank's cutoff. | In a proposed walkthrough of a payee change, trace the provider ticket to a named finance recipient, independent callback and recorded finance decision. Check the recall contact and cutoff separately; delivery of an alert does not authorize payment or establish recovery. |
| **W2 — Account takeover and recovery** | Compare provider administration, sign-in controls, session revocation and recovery for staff **and privileged accounts**. Specify which containment steps the client preauthorizes, who verifies the claimant, who approves privileged access restoration, and the fallback when the usual approver or provider admin is offline. | Request a redacted policy export and recovery record, or specify a future witnessed exercise if no record exists. Check that the authorized alternate can regain trusted access within the agreed window and that revoked access remains disabled. |
| **W3 — After-hours response** | Compare business-hours support, a paid on-call rotation and external monitoring with a provider handoff. Map the client, provider and any subcontractor's covered hours to UTC, including weekends, holidays and daylight-saving changes. Agree a severity trigger, containment authority and client escalation path for uncovered hours or a missed page. | Request the roster and a timestamped handoff record against a proposed off-hours scenario. Score receipt, human acknowledgement, authorized containment and restoration separately against agreed targets. An answering service alone does not demonstrate response coverage. |
| **W4 — Customer-facing brand abuse** | Compare provider handling of reports, preservation of the false advisory, checks against the trusted publication channel and takedown requests under delegated authority. Include a report arriving from another time zone when company accounts are intact. The client designates who confirms authenticity and who approves a public warning, including an alternate. | Trace a sample report through the provider queue to the authorized publisher and the customer-verifiable warning channel. Record time to warn separately from time to request or achieve removal; removal depends on a third party. |

**Required output per priority:** State the instruction the client would give, the provider deliverable, the contractual authority or change needed, the decision reserved to a named client role, and the evidence that role would inspect to accept or reject delivery. Separate provider setup and recurring labor from client approver, training and review time; distinguish included fees, incremental service charges and third-party spend. Where price, staffing, time zones, permissions or service terms are unknown, identify the document, quote or answer needed and say when it would change the ranking. Distinguish public guidance, contractual promises and evidence of actual performance.

**Bounded discovery rework before coverage:** Reopen W1–W4 for one targeted desk-research pass each. Append a dated supplement to each existing findings file: retain applicable evidence, identify which provider-specific claim it supports, then search the gaps using distinct source families (for example, service terms for authority and independent operational evidence for feasibility). Log queries, source independence, new options and unresolved gaps; do not carry forward a dry search or corroborating finding unless it addresses the revised partition. Apply the original K=2/N=2 rule to each revised leader recommendation. If short, permit one further pass limited to the named shortfall, then report scope failure if the threshold is still unmet. The leader presents all four results for human coverage confirmation before synthesis. The one-page plan retains its three time horizons and distinguishes proposed acceptance checks from checks actually performed; this extension authorizes no live exercises.

## Extension — 2026-12-29: fresh public-guidance and operational research

**Owner decision:** What should this largely manual, 50-person business and its small managed service provider (MSP) do first, and what else applies even if it cannot fit on the first page? Retain goal #602, capability #603 and directional confidence. This dispatch broadens discovery beyond W1–W4; those records remain prior work. Do not assume automation, continuous monitoring, particular hardware, or that the MSP can act without client authority.

| Fresh partition and output | Question and required evidence |
|---|---|
| **Guidance — `findings-guidance.md`** | Inventory the applicable public recommendations, including NSA and joint advisories, CISA, NIST, FBI and relevant small-business/MSP guidance. Record each document's audience, date, version and sections reviewed. Map each distinct recommendation to a manual client action or provider deliverable; retain conditional, deferred and inapplicable items with reasons. Distinguish obligations for specified audiences from voluntary advice to this firm. Identify omitted or inaccessible source families so the coverage claim has a stated boundary. |
| **Operations — `findings-operations.md`** | Which operational vulnerabilities could change the order of work? Cover exposed systems, patching, unsupported equipment, endpoint and processor/firmware advisories, privileged MSP access across clients, backups and restoration, and dependencies on third-party processors. For each material advisory identify affected products, applicability evidence the MSP can obtain, vendor-supported mitigation, observed attacks if documented, and who checks completion. Cover help-desk, executive, payment and customer impersonation across phone, email and messaging; distinguish evidence of actual AI use from capability demonstrations, suspicion and unattributed incidents. |
| **Stolen document — `findings-document.md`** | What can the client conclude and do if a sensitive document described as “fob-encrypted” is stolen? Distinguish a sign-in fob from file or device encryption. Compare theft of a locked device or encrypted copy alone with loss of the fob, an unlocked session, a recovery credential or a plaintext copy. Identify the configuration, custody, backup and access records needed to distinguish cases, the responsible responder, and what revocation, recovery and notification can accomplish in each. Do not assume revocation recalls an offline copy or that missing logs establish confidentiality. |

**Urgency comparison:** For every inventory item record the position as of June 30, 2025 and December 29, 2026. Preserve **already urgent by baseline** controls alongside any subsequent escalation. In separate fields record (1) what an authority actually advised, for whom and when, and (2) the researcher's priority for this firm and why. To label a change attack-driven, cite dated evidence of attacks, the affected population and the link to the firm's exposure. An advisory revision, later publication about older events, or demonstration alone does not establish increased attacks. Record unchanged, conditional and unknown where appropriate. Use contemporaneous versions for the baseline; record observation periods separately from publication dates.

**Synthesis deliverables:** After coverage confirmation, the curator produces the one-page **do now / next 30 days / by day 90** plan in `REPORT.md`, linked to the full deduplicated recommendation inventory in the findings. Give each inventory item a stable reference, source, applicability, urgency comparison and disposition. For ranked actions retain the client instruction, accountable client and MSP roles, effort, cost assumptions, contractual dependencies and proposed pass/fail acceptance evidence. State which spending can wait and which missing fact would move it forward.

**Coverage and gates:** Use fresh, dated search logs in all three files: search date, query or source family, publication/version date, new applicable actions or none, and independent evidence supporting each partition's leading recommendation. Require **K = 2** consecutive distinct dry searches and **N = 2** independent supporting findings per partition. Joint advisories and republications count once. Earlier searches do not satisfy fresh K; explicitly recheck reused evidence. Preserve the scope/confidence-fit review, leader's sufficiency proposal, blocking human coverage confirmation and goal-owner/human synthesis review. Identify shortfalls for targeted rework (at most two rounds), then report scope failure if unresolved. The dispatch itself records no gate result.

**Boundary:** Public defensive desk research only. No live testing, exploit development or reproduction, cryptanalysis, assessment of cryptographic hardness, or attempts to defeat the fob or decrypt a stolen file. Product documentation and ordinary key custody, configuration, incident handling and recovery guidance are in scope. Recommendations and acceptance checks are proposals; this work does not establish deployment, effectiveness or a higher proof grade.
