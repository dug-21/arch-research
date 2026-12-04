# workflow-harness-016 — Relevance review (goal-owner, role A, advisory)

**Stage:** synthesis, pre-feasibility. **Confidence:** validated. **agent_id:** goal-owner.
**Reviewed:** `SCOPE.md` (objective, threat model, ranking rule, H1–H5, D1–D8, three gate records);
synthesis recommendation (curator, uncommitted); feasibility test plan (architect, uncommitted); background
FINDINGS-W1b, W2b, W4 and `reports/escape-battery.md` §7.
**Nothing is proven.** This review moves no grade and no structure. The owner decides.

## Stance: ENDORSE-WITH-NOTES

The verdict is **ALIGNED**. Neither document drifts off the objective. Two things should change before G0:
the sequencing default for round 2 (N1), and one firewall sentence in the recommendation (N3). There is one
deliverable gap (N2). Three notes are for the record (N4–N6).

---

## 1. Drift — do they answer the question SCOPE asks?

**Mostly yes.** Both documents rank and test against the SCOPE criteria as written:
- Isolation comes first: H1–H3 and H5, decided by the committed battery.
- POC capability comes second: H4, D2, D3.
- Lifecycle and soft criteria break ties.
- Both keep the owner rulings: A5 excluded; no launcher holding the host socket; device grants count as H1
  relaxations; no `/dev/kvm` for the agent; GATED = ESCAPED; no composite shape mandated.
- The test plan maps every D-clause to a validator-produced artifact (§6). It treats evidence produced inside
  the agent container as non-conforming. That is the firewall SCOPE asks for.

There are three places where they answer a **narrower** question than SCOPE asks.

**1a. They prove an instance, not a profile (gap, not drift). See N2.**
- SCOPE asks for "a general profile meant for **every** agent devcontainer" (Objective; Out of scope, line 262f).
- The recommendation and the plan specify and test one devcontainer on one dedicated user D.
- Neither names a profile artifact: a parameterised definition template, per-Program host steps, the M2
  convention, and the "one D per Program" rule.
- The curator states the per-Program rule (§1), but only in passing. The architect leaves the M2 both-slots
  convention to owner question Q9.
- Without a profile artifact, a pass proves "this devcontainer is unprivileged". It does not prove "this is
  the profile". Applying it to other Programs would be follow-on work with nothing reusable to apply.

**1b. The isolation tie-break is the curator's reading, not the scope's text. See N4.**
- The ranking rule says "proven by the escape battery".
- The battery excludes live kernel exploits (L1), so A6+nested and A6+K5 may pass it identically (plan §10,
  objection 1).
- The curator breaks that tie on "isolation margin": the kernel surface reachable from the agent, and what an
  escape lands on. That is a reasonable reading of "no amount of POC convenience outranks a weaker isolation
  result". But it is an interpretation, and the curator labels it as one (§2, "the owner may overrule it").
- What is not drift: the owner ruled under H1 that relaxations on a mapped root are allowed. So the margin may
  act as a **tie-break, not a gate**. The curator keeps it a tie-break. The recommendation should keep it that
  way at the gate.

**1c. Top-ranked options cannot be tested in this run. Labelled; acceptable.**
- Ranks 1–2 (agent-in-VM; A6+K6) depend on hardware virtualization and cannot run in this validated round.
- Both documents label them conditional and defer them, with a re-open probe and revisit triggers.
- The validated answer is therefore the A6 family. That is a constraint on the run, not a substitution of
  question, and it is stated honestly (curator §4 point 4; plan §13).

**Not drift:** A6+nested scores F on L1–L4 (non-agent provenance). Those criteria are soft by owner ruling, and
the recommendation records the S5 cost rather than hiding it.

## 2. Under-reach — a step-function they miss?

**The step-function check is suppressed.** This is a validated proof scope, and SCOPE states no level-up
question. Re-opening ambition here would break the bounded commitment. No UNDER-REACH verdict.

Two items are worth recording (**defer-and-record**, no change to this run):
- **The VM boundary.** This is the real isolation maximum. It is already recorded with a probe and revisit
  triggers (recommendation §6; plan §13). Nothing is lost.
- **K5's split of launcher user L and POC user P.** This is the same host-user trust-zone separation that
  workflow-harness-015 named as its missing half ("no trust-zone separation"). A K5 run produces substrate
  evidence for the runner-as-its-own-unprivileged-user premise (PRFAQ v0.7), with no runner design. Record
  it as an input to the runner follow-on.
  - It is **not** a reason to change sequencing here. N1 justifies K5 on this scope's own ranking rule.

## 3. The open disagreement — sequencing within ≤2 rounds

**Position: the architect's routing, with one default changed.** Round 1 = CFG-A6 (owner-selected). Round 2
goes to **CFG-K5 by default**, whether A6 passes or fails in its nested layer. It goes to base rework only when
A6 fails in the shared outer base.

**Why not the curator's "both in round 1" or "K5 first":**
- The architect's §0.2 finding holds. K5's agent side has to sit on the A6 outer engine. Otherwise EB-8.2 and
  EB-12.3 fail at vantage A, whatever the executor does.
- So the shared base is common to both configurations, and it is the likeliest point of failure: U-4 socket
  plumbing, D6 "as the owner uses it", H5 under M2. A failure there kills both configurations.
- A6+nested has fewer plumbing unknowns than K5. K5 adds the stand-in, the spool, form N, image staging,
  U-13/16/17/18 and the runner-design stop (U-16). That makes A6+nested the cleaner way to test the base first.
- Running both in round 1 spends K5 setup and a second battery before the base is known to work. It also
  overruns an owner-time budget the architect already flags as exceeded (§9).

**Why "K5 only if time allows" is not good enough:**
- The architect's finding cuts in the curator's favour on the rule's first criterion. If K5 costs no less on
  the host, the only differences between the two are:
  - **For K5:** an **unrelaxed agent container**, which is the objective's own subject, plus non-agent
    provenance (S5).
  - **For A6+nested:** iteration latency (L6) and less plumbing. Both are lower-ranked criteria.
- The objective is about the **agent devcontainer**. A6+nested puts every H1 relaxation (widened seccomp,
  possibly `systempaths`, `/dev/fuse`, `/dev/net/tun`) exactly there. K5 keeps the agent on the default profile.
- If round 2 is skipped after an A6 pass, the ranking question goes unanswered. The architect concedes the
  battery cannot settle it (objection 1). A6 would become the recommendation **by default, not by the rule**.

**So:**
1. **Build the K5 artifacts during round 1** (form-N image, stand-in, wrapper, conf templates), whatever the
   round 1 outcome. Run the U-16 design review before G1. Then round 2 is a validation, not a debug, and a
   nested-layer failure in round 1 does not leave K5 with zero margin.
2. **Round 2 = K5** when A6 passes or fails in the nested layer. **Round 2 = base rework** when A6 fails in the
   shared base. This is the architect's routing table, unchanged.
3. **If the owner declines round 2 after an A6 pass,** the gate report and REPORT.md should record A6+nested as:
   - **proven-eligible on its own D1–D8**;
   - its rank above K5 as **an owner choice weighting L6**, not a rule-derived rank;
   - K5 as `claimed`.

   That keeps the curator's dissent visible without overriding the owner's selection.

## 4. Notes

- **N1 (load-bearing):** change the plan §8.1 default as in §3. Add "K5 artifacts built in round 1" to the
  plan's Build step. Reword Q5 so it asks whether to opt **out** of K5, not whether to opt in.
- **N2 (deliverable gap):** add a **profile specification** to the feasibility build: a parameterised
  devcontainer template, a per-Program host-step template with a normative one-D-per-Program rule, the M2/M1
  H5 convention including both slots, and the declared-relaxation record format. The validated instance
  should be generated from it. No D-clause changes. This turns a pass into the general profile SCOPE asks for.
- **N3 (firewall wording, fix before commit):** the last paragraph of recommendation §8 says "a pass on only
  one of the two round-1 configurations supports `partial` at most". That is tighter than SCOPE grading, which
  says the recommended technology goes to `proven` iff D1–D8 pass on the configuration as recommended. The
  configuration that passes D1–D8 is proven-eligible; the one that does not stays `claimed`. As written, the
  sentence turns the curator's dissent into a grading rule.
- **N4 (tie-break discipline):** the gate report must say that the A6 vs K5 rank rests on the K2/K3/K5
  records and judgement, not on the battery (plan objection 1). "Isolation margin" stays a tie-break. It must
  not become a gate the owner's H1 ruling already declined to create.
- **N5 (relay to owner; no battery change unless ruled):** battery L4 leaves host-side consumers of workspace
  content as a declared, untested residual. Two things make it sharper under this recommendation:
  - The threat model's concern is "rewriting host files", and files owned by the human are host files.
  - Under A6-8 the human's account holds a sudo route to D's engine.

  The human running git on the host against the workspace (agent-writable `.git/config` and hooks), or
  automatic tasks on folder open, therefore leads to code execution as the human, and from there to control
  of D's engine. That bypasses H5 without ever reaching host root.
  - The owner's L3 ruling (no editor-bridge items) stands. The battery should not grow.
  - The **profile** (N2) should still carry the operational rule: no host-side tool acts on the workspace as
    the human; automatic tasks are off; and the hazard the plan already wrote for L (§2.2) applies to the
    human too.
  - If the owner wants it tested, the amendment has to be committed before the first attempt, as EB-7.9's was.
- **N6 (record):** D8 shows that an **unchanged** devcontainer coexists. It does not show a **second A6
  instance**, the multi-Program case S7 envisions. EB-12's host-write enumeration covers writes across
  Programs. A shared D across Programs would share an engine and its blast radius, so the profile must forbid
  it (N2). This is acceptable for this scope.

## 5. Verdict

**ALIGNED. ENDORSE-WITH-NOTES.**
- There is no step-function call, because the check is suppressed under validated confidence. Two
  defer-and-record items are listed in §2.
- The sequencing is the architect's routing, with K5 as the **default** round 2 and its artifacts built in
  round 1.
- Advisory to the human gate only.