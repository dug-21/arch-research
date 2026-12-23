#!/usr/bin/env python3
"""Build one shakedown arm workspace OUTSIDE the repo (own git root, so neither the repo's opencode.json (live-store
MCP) nor its settings.local.json hooks can load). usage: arm.py <armdir> <runid> <harness:claude|opencode> <model>"""
import json, os, shutil, subprocess, sys
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "/workspaces/arch-research"
sys.path.insert(0, os.path.join(W, "port")); import build_port  # noqa: E402
arm, runid, harness, model = sys.argv[1:5]
arm = os.path.abspath(arm)
if os.path.exists(arm): raise SystemExit("arm exists: " + arm)
os.makedirs(arm)
shutil.copytree(os.path.join(W, "task/fixture"), os.path.join(arm, "fixture"), ignore=shutil.ignore_patterns("expected"))
shutil.copy(os.path.join(W, "task/SPEC.md"), arm)
os.makedirs(os.path.join(arm, "work")); os.makedirs(os.path.join(arm, "gate"))
sub = {"{CURATOR_ID}": os.environ.get("W5_CURATOR_ID", "factory-curator"), "{RUNID}": runid, "{ARM}": arm, "{CHECKER}": os.path.join(W, "task/check_task.py")}
t = open(os.path.join(W, "protocol/SHAKEDOWN.md")).read()
for k, v in sub.items(): t = t.replace(k, v)
open(os.path.join(arm, "SHAKEDOWN.md"), "w").write(t)
# garage sources, copied verbatim (one source for both harnesses)
shutil.copy(os.path.join(REPO, "CLAUDE.md"), arm)
os.makedirs(os.path.join(arm, ".claude/agents")); os.makedirs(os.path.join(arm, ".claude/rules"))
for r in build_port.ROLE: shutil.copy(os.path.join(REPO, ".claude/agents/factory", r + ".md"), os.path.join(arm, ".claude/agents"))
shutil.copy(os.path.join(REPO, ".claude/rules/unimatrix-access.md"), os.path.join(arm, ".claude/rules"))
UMX = os.path.expanduser("~/.unimatrix/bin/unimatrix")
if harness == "claude":
    json.dump({"mcpServers": {"unimatrix": {"type": "stdio", "command": UMX, "args": ["mcp-stdio"]}}},
              open(os.path.join(arm, ".mcp.json"), "w"), indent=1)
    src = json.load(open(os.path.join(REPO, ".claude/settings.local.json")))  # the 8 F7 hook events, verbatim
    json.dump({"hooks": src["hooks"], "permissions": {"defaultMode": "bypassPermissions"}},
              open(os.path.join(arm, ".claude/settings.json"), "w"), indent=1)
else:
    repo_oc = json.load(open(os.path.join(REPO, "opencode.json")))
    cfg = {"$schema": "https://opencode.ai/config.json",
           "provider": repo_oc["provider"],  # copied verbatim, not changed
           "instructions": [".claude/rules/unimatrix-access.md"],  # CLAUDE.md is read natively (AGENTS.md absent)
           "mcp": {"servers": {"unimatrix": {"type": "local", "command": [UMX, "mcp-stdio"], "codemode": False}}},
           "agents": build_port.agents(os.path.join(arm, ".claude/agents"), model)}
    json.dump(cfg, open(os.path.join(arm, "opencode.json"), "w"), indent=1)
    os.makedirs(os.path.join(arm, ".opencode/plugins"))
    shutil.copy(os.path.join(W, "plugin/unimatrix-w5.js"), os.path.join(arm, ".opencode/plugins"))
subprocess.run(["git", "init", "-q", arm], check=True)
print(arm)
