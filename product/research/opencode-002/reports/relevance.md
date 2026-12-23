# opencode-002 — Synthesis relevance review (goal-owner, role A, advisory)

**Reviewer** goal-owner. **Date** 2026-12-23. **Read** SCOPE.md, REPORT.md, findings-W5.md, reports/gate-W5.md. Graph not modified; position #469 not edited.
**Confidence** validated (proof scope) → step-function check **suppressed** (no level-up question in the scope); one opportunity recorded below as defer-and-record only.

## Verdict: ALIGNED, with two qualifications

The run answered the question asked: can OpenCode host the garage across Claude, non-Claude frontier and local models, what must be built, and is it worth it. It answered on all four expected outputs (recommendation per path, parity table, ranked backlog, cost/benefit plus staged plan). Dual-home / park-local is the right call. It is not drift.

## 1. Relevance / target fidelity

- **Answered:** hosting parity per path, delivery gate, nesting gate, the build list (UMX-1..11), cost/benefit. Strong points: it found that the main proof-bar blocker (provider/model attribution, #464) fails on the Claude Code baseline too. That moves the blocker out of "which harness" and into Unimatrix. This is the most useful result in the run.
- **Qualification 1 — the owner's aim is "many models from one harness"; the mechanism for that was not exercised.** F2 (per-agent model assignment) is `needs-enhancement` and **not exercised on any path**. Every arm set the model per session. "One harness, many models" was shown as *swap the session model*, not *assign models per role inside one run* (e.g. a Claude leader with GPT or local specialists). That mixed-model team is the configuration the dual-home bench will actually want. It is also the only configuration where "park local for control roles, allow it as specialist" can be tested. REPORT §1 recommends that topology without evidence for it. **Required before the bench is called usable:** one arm with the generator's alias→`provider/model` mapping and at least two models in one run tree.
- **Qualification 2 — "many" is n=2 models plus one local.** One OpenAI model, one local model (qwen3:30b-a3b, n=3), Opus 5.5 not run. That is enough to answer "can it host," which was the question. It is not evidence about "frontier and non-frontier" broadly. The REPORT's dissent 3 says so. Keep that caveat in the owner ruling.

## 2. Constraint alignment

- The firewall held: #245 stays `partial`, nothing is `proven`, and the validator ran outside the SUT. Weighted correctly.
- **Target mismatch at scoping, not in the run:** gate-W5 notes #245's own `done_when` needs declaration-driven routing, which SCOPE put out of scope (#86 / C3). This scope could never carry #245 to `proven`. It did not over-claim, but the capability target was mis-aimed. See the gap check.

## 3. Gap check → frontier-change (D3), recommend

The decomposition conflates two capabilities under C2 #245:
- (a) **multi-model harness hosting**: explicit per-session and per-agent model assignment, Unimatrix delivery and telemetry intact. This run evidences it at `partial`.
- (b) **declaration-driven routing**: interprets declarations, selects eligible model, logs decisions. That is C3/#86 territory.

Recommend the owner split #245 (or add a capability for (a)), so (a) can reach `proven` on this run's kind of evidence plus UMX-1/UMX-2 and F2. Otherwise C2 stays `partial` indefinitely for a reason unrelated to the harness.

Also: **UMX-1 (model attribution) gates the owner's aim regardless of harness.** Multi-model comparisons that the KB cannot attribute do not compound, so they cannot serve objective 2. UMX-1 should be sequenced ahead of any comparison runs on the bench, not alongside them. The REPORT ranks it #1. The staged plan's step 2 (run comparisons now, against testplatform) is acceptable only as hosting rehearsal, not as comparison evidence.

## 4. Dual-home / park-local vs the owner's aim

- **Dual-home: right.** Migration buys nothing on Claude (equal cost and quality), and the blockers sit in Unimatrix either way. Park would abandon the only tested route to the aim. Dual-home with OpenCode off the critical path serves the aim at bounded cost. Watch the real cost: `build_port.py` drift and the `experimental.step` pin. Set a stop condition: if a v2.6.x→next OpenCode upgrade breaks the plugin before UMX-4 ships, re-rule.
- **Park-local: right for control roles, but scope the park correctly.** Evidence is one model, one size, n=3, with fabricated success. Park **qwen3:30b-a3b as leader/validator/curator**, not "local models." Re-enter when: a larger or tool-tuned local model passes the task checker without fabrication in 3/3, **or** F2 lands and a local *specialist* under a Claude leader is tested with external structural checks.
- The non-frontier half of the aim ("frontier and non-frontier") is therefore **open, not answered negatively**. Say that in the owner ruling.

## 5. Step-function (suppressed: proof scope; recorded as defer-and-record)

Opportunity: once UMX-1 and F2 exist, the bench becomes a **method-vs-model ablation instrument**: run the same factory protocol with role-by-role model swaps and attribute gate outcomes to model versus method. That turns the garage's reflexive loop (#66) from anecdote into a controlled comparison, a step change for objective 3. Cost: UMX-1, F2 alias mapping, a small fixture suite, plus model spend. **Recommendation: defer-and-record.** Frame it as a separate directional scope after UMX-1. Do not fold it into this run.

## Asks for the owner gate (advisory)

1. Accept dual-home; record park as scoped to qwen3:30b-a3b control roles, with the re-enter conditions above.
2. Treat F2 (mixed-model run tree) as a precondition for calling the bench usable.
3. Rule on splitting #245 into hosting versus routing.
4. Sequence UMX-1 before any comparison run whose results enter the KB.
