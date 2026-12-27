# wfh-018 — Validated: is an LLM judge a valid loop terminator, and does a cross-vendor judge help? (M-1)

**Status:** proposed — approved as a scope at the wfh-012 Round-3 owner gate (2026-12-26), extended by the owner
with cross-vendor arms. Not launched.
**Theme:** `theme:workflow-harness` · feeds seeds **H10** (stage 1) and **H11(a)** (`product/factory/themes.md`)
**Goal(s):** #19 · bears on #66 (any loop that stops on a model verdict)
**Capability target(s):** none directly. The output is a factory position on stop conditions.
**Confidence-required:** validated (replay; stage 1 needs no agent sessions)
**Cycle topic / Issue:** `wfh-018` / to be opened at launch by the leader
**Executables:** branch `research/wfh-018`, path `poc/`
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
| J2 | **Evidence-required rubric (redesigned 2026-12-27).** Haiku with the same inputs as J0, but the prompt makes FAIL the default. Before it may pass, the judge must list each requirement in the issue brief and quote the diff hunk that satisfies it. Any requirement without a quoted hunk means FAIL. This tests whether forcing the judge to cite evidence cuts false passes. *Why it was redesigned:* both earlier candidates duplicate J0. J0 already receives the issue brief (`drive.py` `judge()`). Its truncation never applies: none of the 55 P1 gate files has more than 30 diagnostics, and no diff is over 60k characters (checked 2026-12-27). |
| J3 | Haiku with an explicit pristine check: "did any pre-existing test change?" This targets the pristine-kind miss. |
| J4 | **No judge.** Stop when the visible gates are green. Costs nothing; this is the executable-only baseline. |
| **J0o** | **Harness control:** J0's model and prompt, run through the OpenCode judge agent (below) instead of `claude -p`. J0o vs J0 is the harness effect. |
| **J5** | **Cross-vendor:** the same frozen prompt on an OpenAI model, run through the OpenCode judge agent. Pin and record the exact model ID (for example from `openai/gpt-6.x`, chosen at freeze). J5 vs J0o is the vendor effect, with the harness held constant. |
| **J6** | **Pass only if both J0 and J5 pass.** Computed from J0 and J5; no extra calls. |

**Delivery (amended 2026-12-27, owner).** J0–J4 run through `claude -p`, as in P1. J0o and J5 run through
**OpenCode**, which already holds stored OpenAI and Claude credentials. They use a dedicated judge agent: **every
tool disabled**, no MCP servers, no plugins, and the frozen `judge.txt` as the only instruction. The judge agent's
config is frozen and hashed with the prompts. The J0o arm separates the harness effect from the vendor effect.
The owner approved sending P1 diffs to OpenAI (2026-12-26). Record the OpenCode version, the agent config hash
and the exact model IDs under the disclosure convention.

## Prerequisite (resolved 2026-12-27)

OpenCode is the OpenAI route (owner). At launch, confirm with `opencode auth list` that OpenAI and Claude show as
`stored`, and use `opencode models` to pick the model. **Do not copy, print or move the stored credentials.**
Smoke-test the tools-off judge agent on one diff before freezing; a tool call or MCP connection in the
transcript is a rig defect.

**Isolation.** The repo-root `opencode.json` is the owner's config, which carries Unimatrix MCP and Ollama. It
must not load. Run the judge agent from a directory outside the repo, with its own config. Its MCP list stays
empty.

## Measures

- **Harness effect:** J0o vs J0, as FP/FF differences plus per-item agreement. If they differ by more than the
  J0 rep-to-rep spread, report the J5 vendor comparison only against J0o.
- **FP:** judge passes ∧ the run fails scoring, over the **11** finals that fail scoring.
- **FF:** judge fails ∧ the run passes scoring, over the **19** finals that pass.
- **J0o/J5 error correlation** (primary; J0/J5 also reported): the overlap of their FP and FF items. Report Jaccard plus the raw item lists.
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
- **Judge sessions (`claude -p` arms):** tool-less, empty `--strict-mcp-config`, and the A8 hook-free profile with a temp HOME.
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
