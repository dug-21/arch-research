# opencode-002 GATE A (W2): firewall validation

**Validator:** factory-validator (independent; did not build or advise on the artifact). **Date:** 2026-12-23.
**Artifact:** `research/opencode-002` @ `654dcc58bcd9ea416efb1b791c60c06ee17f91c7`, `product/research/opencode-002/poc/w2/**`, inspected in a detached worktree. Nothing was edited.
**Bar read from:** SCOPE.md W2 + Proof bar; #393 fetched live (`context_graph current`, v1, `grade:claimed`).

## Verdict: GATE A **PASS**. #393: recommend **`partial`** (not `proven`)

## Checks

| Check | Result |
|---|---|
| Hashes | `FROZEN.sha256` OK on all 4 files (drive.py, check.py, serve.sh, plugin). `FROZEN.r1.sha256` fails on check.py and plugin. That is expected, because r1 ran on an earlier revision. **Defect:** the r1 plugin and checker bytes are not in the commit, so the r1 code cannot be audited. Mitigation: the frozen r2 checker re-run on the r1 arms gives identical verdicts. On the r2+r3 runs alone, every cell is still n=2 treatment + n=2 control on verifiable code. |
| Binary pin | Live `~/.opencode/bin/opencode` sha256 `e92f7128…6d34f` and `v2.6.7` match ENVELOPE. I observed no infrastructure change. |
| Re-run check.py | I re-ran it on copies of all 10 arms, and every verdict.json is byte-equivalent to the committed one. On arms: 4/4 PASS ×6. Off arms: 4/4 CONTROL-OK ×4. tool_audit OK in all 10. |
| Canary in the model's reply | I spot-checked raw streams and exports. The canary appears in `assistant` text parts. The injected block is a separate `synthetic` message with the `<unimatrix-context>` wrapper, and that wrapper is absent from the reply text. Case B: the child's own assistant message carries `UMX-CHD-…` and the parent relays it. Case D replies carry ADM+PCP, and the check keys on PCP, which only re-injection could supply. Ledger: 30 `inject` records, 5 per on-arm, as designed. Controls reply `NONE`. |
| check.py not self-confirming | The commitment is sha256 of a 48-bit random value that lives only in plugin memory and the injected message, and the ledger holds only the hash. Search corpora are assistant-only: `type:text` events per sessionID, and `assistant` export messages that exclude reasoning. Synthetic and user text are excluded structurally, and I confirmed this in the data. The self-test covers green, red, forged-same-shape and fresh-fake, and all behave. **Gap (minor):** the self-test does not feed injected/synthetic text into the corpus to prove the exclusion. The exclusion is verified here by inspection, not by a test. |
| Route guard | `forbidden_env_in_descendants: []` in all 10 arms. In the Claude arms, entrypoint is `opencode` and the route set is exactly `(anthropic, login)` (subscription). The `credential: null` lines are non-route records. This is self-reported by the rig's own `/proc` scan and the subprocess transcript, and is **attested, not independently measured**. The multi-account configDir is "off" per config only, not probed. |
| Request side | Claude: canary seen in the subprocess transcript user content in all arms. OpenAI: seen in `ws.send` for r2/r3. In r1, B–D are false because the capture was not yet built. The echo still passes there, and the echo is the bar. |
| Re-execution | Not done. The re-run of check.py plus the n=3/2 per cell was sufficient, and a re-execution would spend plan usage. |

## What GATE A establishes

On OpenCode v2.6.7 (pinned binary), a native v2 plugin using `experimental.step` delivers model-visible context at four points: first admission, first child step, resume in a new server process, and the next prompt after **manual** compaction. This holds on Claude Agent (`claude-agent/haiku`, subscription route) and OpenAI (`gpt-6.3-astra`), at n=3 per cell with n=2 clean controls. It also shows delivery survives Claude Agent's `disableAllHooks` and system-part skip (#395).

## What it does not establish

- **The payload is synthetic.** No Unimatrix retrieval was done and no selection-versus-delivered correlation was made. This proves the channel, not memory.
- **Manual compaction only.** In-step auto-compaction was not measured.
- **One model per path:** Haiku only on Claude; no Sonnet or Opus. W2b (API key) is dormant, so the Claude side holds on the Agent route only.
- **Not tested:** dedup or size budget for blocks that accumulate across phases, live-client reconnect, event-stream loss, duplicate credit, cross-repo isolation, and a standalone Claude Code comparison.
- **Experimental hook.** Every result is pinned to v2.6.7.

## #393 clause mapping (done_when)

| Clause | Status |
|---|---|
| Matched trials: standalone Claude Code, OpenCode ChatGPT, OpenCode Claude Agent | 2 of 3. No standalone Claude Code arm. |
| Capture prompt, tool outcomes, lineage, resume, compaction **into the Unimatrix store** | Not done. The ledger is a local file. |
| Selection vs actual model-visible memory, first parent/child + resumed/post-compaction | Model-visible delivery is **met** (synthetic). The selection side is not done. |
| No duplicate credit after disconnect; no cross-repo leakage | Not done (W6/W7). |
| Record effective model/credential class and losses | Partly met (envelope, route records). |
| Trace injection field per provider; test Claude Agent disabled hooks and system-part gap | **Met.** |

The blocker to `proven` is **scope, not evidence quality**. The evidence is sound for what it covers, but #393's own sentence asks for retrieval, store capture, credit and isolation, and W2 did not attempt those. Recommend `grade:partial` with `proven_by` recording this commit, the matrix, and the envelope: v2.6.7 / binary sha, Haiku plus gpt-6.3-astra, manual compaction, synthetic payload, n=3 treatment / n=2 control.

## Remedies (non-blocking for GATE A)
1. Commit the r1 plugin and checker, or label r1 as unauditable code.
2. Add a self-test case that feeds the synthetic block into the corpus and expects FAIL.
3. To move toward `proven`: a real retrieval payload with selection→delivery correlation, auto-compaction, store capture, and the W6 dedup and isolation tests.
