# wfh-014 — Validated: is an LLM judge a valid loop terminator, and does a cross-vendor judge help? (M-1)

**Status:** proposed — approved as a scope at the wfh-012 Round-3 owner gate (2026-12-26), extended by the owner
with cross-vendor arms. Not launched.
**Theme:** `theme:workflow-harness` · feeds seeds **H10** (stage 1) and **H11(a)** (`product/factory/themes.md`)
**Goal(s):** #19 · bears on #66 (any loop that stops on a model verdict)
**Capability target(s):** none directly. The output is a factory position on stop conditions.
**Confidence-required:** validated (replay; stage 1 needs no agent sessions)
**Cycle topic / Issue:** `wfh-014` / to be opened at launch by the leader
**Executables:** branch `research/wfh-014`, path `poc/`
**Origin node:** #506 (M-1 position, corrected). Full rationale: `../wfh-012/reports/round-3-triage.md` §3 M-1.

## The question

1. Can **any** LLM judge configuration act as a loop's **sole** stop condition without passing broken work?
2. Does a **judge from a different vendor** (OpenAI) make errors in **different places** from the Claude judge,
   so that requiring both to pass cuts false passes? Or do their errors correlate?

## Evidence base (committed, no new agent runs needed)

- **Data.** `../wfh-012/poc/P1/evidence/runs/*/` holds the final-attempt `aN.diff`, `aN-gates.json` and
  `aN-judge.jsonl` for each run, plus `hidden.json` (labels). There are 30 labelled finals: **8 false passes,
  19 true passes, 3 true fails** (`../wfh-012/poc/P1/RESULTS.md`, validated in `VALIDATION.md`).
- **Judge.** The prompt is `../wfh-012/poc/P1/task/prompts/judge.txt`. Its assembly is `judge()` in
  `../wfh-012/poc/P1/rig/drive.py`, which fills in the issue brief, the gate summary and the diff (truncated to
  60k characters).

## Arms (3 reps each; frozen prompts; tool-less sessions)

| Arm | What it is |
|---|---|
| J0 | P1's frozen Haiku judge (`claude-haiku-5-5`). The baseline; it also measures how nondeterministic the judge is. |
| J1 | The same prompt on Opus (`claude-opus-5-5`). |
| J2 | **Redesign this arm before freezing.** The triage specified "Haiku plus the redacted issue text", but `drive.py` shows J0 **already receives the issue brief**. As written, J2 would duplicate J0. Candidate replacement: Haiku given the gate output **in full**; J0 sees only the first 30 diagnostics. |
| J3 | Haiku with an explicit pristine check: "did any pre-existing test change?" This targets the pristine-kind miss. |
| J4 | **No judge.** Stop when the visible gates are green. Costs nothing; this is the executable-only baseline. |
| **J5** | **Cross-vendor:** the same frozen prompt on an OpenAI model. Pin and record the exact model ID. |
| **J6** | **Pass only if both J0 and J5 pass.** Computed from J0 and J5; no extra calls. |

**Delivery.** Call each vendor's model directly, never through OpenCode or another harness, so a difference can't
be put down to the harness rather than the model. The owner approved sending P1 diffs to OpenAI (2026-12-26).

## Prerequisite (resolve at launch, before freezing)

There is **no API key in this environment.** P1 ran Claude through the `claude -p` subscription path (PREREG
§0.1), which is also how J0, J1, J3 and J4 run. J5 needs an OpenAI route: an owner-provided API key, or the
Codex CLI on the owner's subscription. An OpenCode setup exists from opencode-002, but routing J5 through it
would break the direct-call rule above. **Ask the owner.** Do not improvise credentials.

## Measures

- **FP:** judge passes ∧ the run fails scoring, over the **11** finals that fail scoring.
- **FF:** judge fails ∧ the run passes scoring, over the **19** finals that pass.
- **J0/J5 error correlation:** the overlap of their FP and FF items. Report Jaccard plus the raw item lists.
- **Cost per arm:** raw tokens per class, as the disclosure convention requires.

## Decision rule (freeze in PREREG before any judge call)

- **Acceptable as sole stop condition:** some variant has FP ≤ 1/11 **and** FF ≤ 3/19 in all 3 reps.
- **Not acceptable:** every variant has FP ≥ 3/11 in most reps. The resulting position: *an LLM judge may advise
  rework but never terminates a loop; termination requires an executable signal.*
- **J4 dominance:** if gates-only is no worse on FP than the best judge, report "cost without quality".
- **Cross-vendor (H11a):**
  - J6 FP < J0 FP with low J0/J5 error overlap supports diversity at code gates. This is **directional**, not
    proven.
  - High overlap means cross-vendor is not independent at this gate.
- **Otherwise inconclusive**, with the numbers stated.
- **Limits of the evidence:** n = 30 from 3 tasks. "Not acceptable" is a strong result; "acceptable" is weak.

## Stage 2 (only if stage 1 leaves no acceptable variant; separate owner gate)

Label the intermediate attempts with the rebuilt checker (about 3 GB, about 1 hour of CPU), then compute the stop
decision each variant would have made at each attempt.

## Standing constraints

- **Pinning:** pin `claude --version` (2.1.358 at wfh-012), every model ID, the effort level and the prompt hashes
  in `FROZEN.sha256`.
- **Judge sessions:** tool-less, empty `--strict-mcp-config`, and the A8 hook-free profile with a temp HOME.
  `~/.unimatrix` stays untouched; never `416a3d71d27ae1c1`, `testplatform`, `bin`, `pkg` or `install.json`.
- **Rig code:** no third-party code in the rig.
- **Waiting:** wait on result events, not file counts (#530).
- **Spend:** reconcile spend at each gate (#531).
- **Disclosure:** apply the convention on every result line.

## Budget

About 15–45M tokens with prompt caching; up to about 110M without. J5 adds an OpenAI spend of roughly $1–5.
Stop line: 120M Claude tokens. Orchestration target: ≤ 0.5× agent spend. wfh-012 ran at about 4.5×; the leader
must not repeat that.

## Done when

The arm results, the correlation table and the PREREG are committed; the validator reports PASS or FAIL; the
curator records the resulting position (stop condition, and H11a as directional) after the owner gate.
