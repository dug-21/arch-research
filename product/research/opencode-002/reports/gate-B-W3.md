# opencode-002 GATE B (W3): nested orchestration, validator report

**Validator** factory-validator (Claude Code, outside the system under test). Not involved in building or advising on the W3 rig. **Date** 2026-12-23.
**Artifact** `research/opencode-002` @ `853507aefffa1074cdf9d6ea7f6716811e4b76b8`, `product/research/opencode-002/poc/w3/**`, rig frozen at `f45920c`. Inspected in a detached scratch worktree; branch not edited. No model runs, no infra/provider changes, no Unimatrix writes.

## Verdict: **PASS** (Gate B continue). Not a proof of #245.

## Bar (SCOPE W3)
"Can an OpenCode primary agent spawn a leader that spawns specialists, each with an explicitly assigned model, with child model overrides governed and lineage preserved for cycle attribution? ... trace across the three model paths." Stop rule: fail only if it holds on both a Claude and a non-Claude path.

| Clause | Evidence checked | Result |
|---|---|---|
| primary → leader → specialist (depth 3) | N1/N2/N3, 9/9 arms max_depth 3, one session per role | met, both paths, mixed providers |
| each with explicitly assigned model | per-session served model vs `agents.config()`; config regenerated and hash-matched per arm | met (see trust boundary) |
| child model overrides governed | OV: override applied silently, detected (4/4). GU: refused by our plugin (4/4). GA: allowlist applied (2/2) | **partial-native**: detectable natively, refusable only by a project plugin (policy hook, removable by anyone who can edit `.opencode/`) |
| lineage preserved | OpenCode `parentID` in exports agrees with plugin step records, all 20 arms | met inside OpenCode |
| ...for cycle attribution | nothing consumed the ids; `context_cycle_review` not exercised | **not met / not tested** |
| three model paths | Claude Agent + OpenAI only; no local provider (infra boundary) | **2 of 3**; local path untestable, not failed |

Stop rule not triggered: no clause failed on both Claude and non-Claude paths.

## Checks performed
1. **Frozen hashes.** `sha256sum -c FROZEN.sha256` all 6 OK at head; each file byte-identical between `f45920c` and `853507a`. All 20 `meta.json` record `agents_py_sha256` a67618c0 / `plugin_sha256` 6be7c180 (frozen values). Earliest arm start 14:00:52Z, 3 s after the freeze commit (14:00:49Z). `selftest.py` is the only non-frozen executable; it was added post-run (as disclosed).
2. **Checker re-run** (`check.py --no-write`, flags reconstructed from `run_all.sh`/meta): all 20 reproduce the stored verdict, `problems: []` everywhere. Self-test re-run on a copy of the evidence: 11/11 OK.
3. **OpenAI served model.** `ws.receive` records carry `servedModel` from `response.created`/`response.completed`. Note: these are the frozen plugin's extraction of the vendor frame, not raw frames; the instrument is frozen and red-tested, so accepted as measured.
4. **Claude served model.** Attribution by content: N3 ×3 each resolves to 3 distinct transcript files (no shared attribution), route `anthropic/login`, entrypoint `opencode`. The checker fails on 0 or >1 candidates. This is **attested** (Claude Code's own `message.model` log), not wire-measured; the report states so correctly.
5. **Override detection (native).** In OV1.r1/OV2.r1 exports, the leader's tool-call input carries `model: openai/gpt-…` and the child `info.model` differs from the configured spec model. Confirmed from OpenCode's own store, not only the plugin ledger.
6. **Refusal.** GU arms: 2 sessions only, no `w3-spec` session; the guard error text appears in OpenCode's leader export (independent of the plugin's own `decision:"rejected"` ledger line). GA: ledger shows `decision:"allowed"` and the child served the allowlisted model.
7. **rc=1.** Exactly the 11 arms with an OpenAI primary have rc=1; N1/N3 (Claude primary) rc=0. Consistent with the disclosed root-session empty-turn defect.
8. **Infra.** Server-descendant env scan in meta shows only W3_* and CLAUDE_CODE_DISABLE_* style vars; no observed infra change in the artifact. Nothing to record under the boundary.

## Self-test independence
Not self-confirming in structure: cases mutate real captures and the checker (frozen pre-run) must flip. Gaps:
- Written post-run by the builder, so case choice could be fitted to known outcomes; mitigated because the checker itself was frozen.
- No red case for Claude transcript attribution (missing transcript, duplicate/ambiguous match), or for a driver that silently fails to export a child (a GU arm would then still need the plugin `rejected` line; I confirmed refusal independently via export text, check 6).
- `GA` arms run under the override judge; nothing asserts the guard decision there (I checked it manually).

## Envelope
OpenCode v2.6.7 (binary sha in `ENVELOPE.json`); `claude-agent/claude-haiku-4-5-20251001`, `openai/gpt-5.6-luna`, `openai/gpt-6-luna`; default `subagent_depth: 2` (D4 at 3); n = 3 nesting, 2 override/guard, 1 allowlist/D4; cheapest tiers; override targets OpenAI only; no Claude→Claude swap, no override into the Claude route.

## What this does not establish
- **Cycle attribution in Unimatrix:** lineage exists in OpenCode; nothing proves `context_cycle_review` sees it (W7 item 5; #245 clause).
- **Local/open path:** untestable here, not failed.
- **Exit-code-1 defect** on OpenAI-primary roots: unfixed; headless automation keying on exit code will misread success.
- **Native governance of models:** OpenCode has none; refusal is our plugin only.
- Claude served model is attested, not measured; idle-stop, child follow-up and resume across restart not measured.

## Grade recommendation
No grade move from Gate B. #245 (C2) stays below `proven` (W5 shakedown, cycle telemetry and graph writes outstanding). If the curator records W3 against a node, it supports at most `partial` for nested orchestration on OpenCode within the envelope above. Remedy to strengthen: a Claude-route transcript-attribution red test, an override into the Claude route, and a W5/W7 run where `context_cycle_review` consumes the parentID chain.
