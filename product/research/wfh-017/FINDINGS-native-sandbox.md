# FINDINGS — Claude Code native Bash sandbox (wfh-017, tech-discovery)

Researcher: factory-researcher · pinned CLI: `claude --version` → `2.1.358 (Claude Code)` (2026-12-27).
Docs fetched 2026-12-27 (live docs = latest; they are NOT version-pinned — see caveat C1).
Evidence class per claim: **DOC** = vendor doc-claim · **LOCAL** = observed here by a raw command (not a test of Claude Code's sandbox) · **UNVERIFIED**.
Posture: research moves structure, not status. Nothing below is `proven`.

## Q1. Does it exist in 2.1.358?
- **DOC — yes, off by default.** sandboxing: "Bash sandboxing runs Claude's shell commands in a sandbox… Sandboxing is off until you turn it on." The CHANGELOG has many sandbox entries in recent 2.1.x lines (for example "Added `sandbox.filesystem.ask`…" and "Fixed sandboxed commands sometimes failing to start on Linux when several sessions run at once"). Docs also gate sub-features on versions ≤2.1.358: "Claude Code v2.1.341 and later hide common credential locations by default" (sandbox-setup), and the `/status` "Sandbox not running" line "requires Claude Code v2.1.327 or later".
- Not run: `/sandbox` or `/status` inside a 2.1.358 session. Treat this as **UNVERIFIED-in-binary**.

## Q2. Linux mechanism, and are bwrap and socat needed?
- **DOC — bubblewrap plus a proxy over socat, plus seccomp.** sandbox-setup: "Install bubblewrap and socat, two programs the Linux sandbox uses." settings-reference: "On Linux and WSL2 the sandbox needs `bubblewrap` and `socat`." sandbox-runtime README: "uses native OS sandboxing primitives (`sandbox-exec` on macOS, `bubblewrap` on Linux) and proxy-based network filtering"; "The network namespace of the sandboxed process is removed entirely, so all network traffic must go through the proxies running on the host (listening on Unix sockets that are bind-mounted into the sandbox)"; "`socat` - Socket relay for proxy bridging". The README also lists `ripgrep` ("for deny path detection") and seccomp: "Blocking uses seccomp filters (x64/arm64 only). If seccomp isn't available, sockets are unrestricted and a warning is shown." The setup page's Dependencies-tab image lists ripgrep, bubblewrap, socat, and "the seccomp filter".
- How writes are blocked (README): "Every write deny on Linux is a read-only bind mount". A denied write shows as "`Read-only file system` on Linux" (sandboxing).
- **LOCAL:** `/usr/bin/bwrap` (bubblewrap 0.9.0; README requires ≥0.4.0, and ≥0.5.0 for some denyRead cases) and `/usr/bin/socat` are both present. `rg` presence was not checked.
- Settings `sandbox.bwrapPath` (managed only) and `socatPath` can point at other binaries.

## Q3. Does it work in an unprivileged, zero-capability container?
- **DOC — yes, conditionally.** The supported route for a container without privileges is `sandbox.enableWeakerNestedSandbox`. troubleshooting: "When Claude Code runs in an unprivileged container, bubblewrap can print `Can't mount proc on /newroot/proc`." settings-reference: "Run the Linux sandbox inside an unprivileged Docker container, where bubblewrap can't mount a fresh `/proc`. Instead the inner sandbox bind-mounts the container's existing `/proc`, which exposes process information… This reduces security; use it only when the outer container already provides the isolation you need." Default `false`.
- bwrap needs unprivileged user namespaces, not file capabilities. README: "Both bubblewrap and the seccomp isolation layer need capability-bearing user namespaces." `privilege-state.txt` shows CapEff=0, no sudo, and a non-root uid. Those facts are irrelevant to a non-setuid bwrap if userns is allowed. Root-in-container would need CAP_SETFCAP (README "Running as root"). That case does not apply, because we run as uid 1000.
- **LOCAL (raw bwrap only, not Claude Code):** `unprivileged_userns_clone=1` and `max_user_namespaces=2147483647`. `bwrap --ro-bind / / --proc /proc --dev /dev --unshare-all true` → exit 0, so a fresh /proc mount succeeded here. `--bind /proc /proc` also gave exit 0. So this devcontainer may NOT need `enableWeakerNestedSandbox`. Whether Claude Code's own wrap succeeds here is **UNVERIFIED** and needs a battery probe.
- **Rootless Podman interaction — load-bearing for wfh-017.** troubleshooting: "programs that create user namespaces, such as Chromium and rootless Podman, can fail in a sandboxed command"; the fix for "Podman: `cannot clone: Operation not permitted`" is to put podman commands in `excludedCommands`, which runs them **unsandboxed**. The alternative `allowNestedUserNamespaces` "can let code escape the sandbox". **Consequence:** the native sandbox cannot wrap the Podman test engine without either exempting podman or weakening the sandbox. That is consistent with the owner term that it is an optional inner layer only.

## Q4. Settings keys, and the `--setting-sources ''` interaction (vinculum open item 8)
- **DOC keys** (settings-reference, `sandbox` object): "`enabled`, `failIfUnavailable`, `autoAllowBashIfSandboxed`, `excludedCommands`, `allowUnsandboxedCommands`, `enableWeakerNestedSandbox`, `enableWeakerNetworkIsolation`, `allowAppleEvents`, `allowNestedUserNamespaces`, `bwrapPath`, `socatPath`, `ignoreViolations`, and `ripgrep`, plus the `filesystem`, `network`, and `credentials` objects". Notable sub-keys: `filesystem.allowWrite/allowRead/ask/disabled`, `network.allowedDomains/deniedDomains/strictAllowlist/allowLocalBinding`, `credentials.files/envVars/preset`.
- **Fail-open default:** "By default, Claude's commands run outside the sandbox when sandboxing is unavailable, such as when bubblewrap isn't installed"; `failIfUnavailable: true` makes Claude Code refuse to start instead (sandbox-setup).
- **Escape hatch:** "Claude can ask to retry a command outside the sandbox… A matching allow rule, auto mode's classifier, or `bypassPermissions` mode can approve the request with no prompt" (sandbox-setup). `allowUnsandboxedCommands: false` turns on strict mode. **Implication for vinculum:** under `bypassPermissions`, the sandbox can be left with no prompt unless `allowUnsandboxedCommands:false` is set.
- **`--setting-sources`:** cli-reference: "Comma-separated list of setting sources to load (`user`, `project`, `local`)". settings-reference: "if you exclude a source with `--setting-sources`… its `filesystem` entries, `Edit` rules, and `Read` deny rules don't apply to the sandbox". For credentials: "Project or local settings: none of the entries apply; User settings: `deny` entries still apply…". troubleshooting says `--settings` and managed settings are separate, non-excludable channels: "`sandbox.enabled`… set in managed settings or with the `--settings` flag".
- **Inference (not doc-stated):** with `--setting-sources ''`, a `sandbox.enabled` placed in user, project, or local files is not loaded. To enable the sandbox under vinculum's isolation flag, pass it via `--settings '{"sandbox":{...}}'` (or managed settings). **UNVERIFIED:** (a) that `''` is accepted as "no sources" in 2.1.358; (b) that `sandbox.enabled` in an excluded user file is actually ignored. The user-credential `deny` exception shows that exclusion is not uniform. Battery should probe both.

## Q5. Subprocesses and backgrounded children?
- **DOC — yes for descendants.** sandboxing: "Programs that Bash, PowerShell, or Monitor commands start run in the sandbox too. Subagents use the same sandbox." Background commands are covered: Monitor "runs a command in the background" and is listed as covered. troubleshooting mentions "a sandboxed background command is still running". The README's namespace note ("The command stays in the namespaces made for it"; a sandboxed command "may not create" a user namespace) is the mechanism that keeps children inside.
- **UNVERIFIED:** whether a `nohup … &` / `setsid` child keeps running after the bwrap parent exits, and whether it stays confined. bwrap normally kills the namespace when the wrapper exits (`--die-with-parent` usage in Claude Code was not confirmed from source). Battery probe recommended.

## Q6. What it does NOT cover (DOC, sandbox-reference + sandboxing)
- **Not a security boundary:** "Bash sandboxing isn't a security boundary. Anyone who can choose the commands Claude runs… can get around it… To limit what Claude Code itself can reach, run it in a container or virtual machine." This supports the owner's "optional extra layer" term.
- Built-in tools are outside it: "Read, Edit, Write, WebFetch, and WebSearch, run outside the sandbox and follow your permission rules", along with computer use and "git commands Claude Code runs for features such as worktrees".
- Configured programs run with full user access: "Command hooks · Local MCP servers · Plugin LSP servers and monitors · Mods · status line command and `apiKeyHelper`". **This matters for vinculum:** hooks and MCP servers are unconfined.
- Unsandboxed shell paths: excluded commands, unsandboxed retries, `!` commands, and "Commands Claude runs when sandboxing fails to start".
- **Reads are mostly open:** "commands can read most of your files, including many credentials"; "Environment variables… and credentials stored in other locations aren't covered."
- **Writes are allowed to cwd plus a temp dir**, and `$HOME` is denied by default: "commands can write to the folder you started Claude Code in and to a temporary folder that Claude Code creates." Whether that temp folder is `/tmp` or a private dir is **UNVERIFIED**. This is relevant to the restored /tmp probe.
- `.git` planting: "A sandboxed command can write to parts of your repository's `.git` folder… git may… run programs outside the sandbox the next time you… run git."
- Loopback on Linux: "Each sandboxed command gets a localhost separate from your computer's."

## Caveats
- C1. The live docs track latest, not 2.1.358. Version gates quoted (≤2.1.341) are below 2.1.358, but behavior is not pinned by binary test.
- C2. The LOCAL bwrap probes show only kernel/userns permissiveness. They do not show Claude Code's sandbox behaviour.
- C3. The CHANGELOG `## 2.1.358` entry was located, but no sandbox-specific line for that exact version was examined.

## Sources (D14) — year omitted: publication year not establishable (all fetched 2026-12-27)
- type: docs · ref: https://code.claude.com/docs/en/sandboxing · title: Bash sandboxing overview · org: Anthropic
- type: docs · ref: https://code.claude.com/docs/en/sandbox-setup · title: Set up Bash sandboxing · org: Anthropic
- type: docs · ref: https://code.claude.com/docs/en/sandbox-reference · title: Bash sandboxing reference · org: Anthropic
- type: docs · ref: https://code.claude.com/docs/en/sandbox-troubleshooting · title: Troubleshoot Bash sandboxing · org: Anthropic
- type: docs · ref: https://code.claude.com/docs/en/settings-reference · title: Settings reference · org: Anthropic
- type: docs · ref: https://code.claude.com/docs/en/cli-reference · title: CLI reference · org: Anthropic
- type: repo · ref: anthropic-experimental/sandbox-runtime (README.md, main) · title: sandbox-runtime (srt) · org: Anthropic
- type: docs · ref: https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md · title: Claude Code CHANGELOG · org: Anthropic
