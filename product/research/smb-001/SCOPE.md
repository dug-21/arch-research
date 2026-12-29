# smb-001 — A 90-day security plan for a recognizable SMB

**Status:** researching (owner approved scope; [confidence-fit review](https://github.com/dug-21/arch-research/issues/110#issuecomment-8194682801))  
**Goal(s):** #582 — Choose 90-day SMB security priorities (primary)  
**Capability target:** #583 — An SMB decision-maker can select and explain the next 90 days’ security priorities (`grade:missing`; Advances #582)  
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
