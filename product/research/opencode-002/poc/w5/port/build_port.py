#!/usr/bin/env python3
"""One-source port (opencode-002 W5): .claude/agents/factory/*.md (Claude Code format, the single source) ->
OpenCode v2.6.7 `agents` config entries. The agent BODY is copied byte-for-byte as `system`; only frontmatter is
translated. Nothing is hand-edited on the OpenCode side, so the two harnesses cannot drift in role text.
Per-role permissions make the single-writer rule (D6/curator-only) MECHANICAL on OpenCode: only factory-curator is
allowed context_store/correct/tag/edge/deprecate; only research-leader may spawn and issue context_cycle."""
import json, os, re, sys

READ = ["unimatrix_context_search", "unimatrix_context_lookup", "unimatrix_context_get", "unimatrix_context_graph",
        "unimatrix_context_briefing", "unimatrix_context_status"]
WRITE = ["unimatrix_context_store", "unimatrix_context_correct", "unimatrix_context_tag", "unimatrix_context_edge",
         "unimatrix_context_deprecate"]
FILES = ["read", "glob", "grep"]
ROLE = {  # role -> allowed tool actions (everything else denied)
    "research-leader": FILES + ["write", "subagent"] + READ + ["unimatrix_context_cycle"],
    "factory-poc": FILES + ["write", "edit", "patch", "shell"],
    "factory-validator": FILES + ["write", "shell"],
    "factory-curator": FILES + READ + WRITE,
}
SPAWN = {"research-leader": ["factory-poc", "factory-validator", "factory-curator"]}


def parse(path):
    t = open(path).read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", t, re.S)
    fm, body = m.group(1), m.group(2)
    name = re.search(r"^name:\s*(\S+)", fm, re.M).group(1)
    d = re.search(r"^description:\s*(.+)$", fm, re.M).group(1).strip()
    if d.startswith("'") and d.endswith("'"): d = d[1:-1].replace("''", "'")
    return name, d, body


def agents(src_dir, model, roles=ROLE):
    out = {}
    for name in roles:
        n, desc, body = parse(os.path.join(src_dir, name + ".md"))
        perms = [{"action": "*", "resource": "*", "effect": "deny"}]
        for a in roles[name]:
            if a == "subagent":
                perms += [{"action": "subagent", "resource": s, "effect": "allow"} for s in SPAWN.get(name, [])]
            else:
                perms.append({"action": a, "resource": "*", "effect": "allow"})
        out[n] = {"mode": "primary" if n == "research-leader" else "subagent", "model": model,
                  "description": desc[:1000], "system": body, "permissions": perms}
    return out


if __name__ == "__main__":
    print(json.dumps(agents(sys.argv[1], sys.argv[2]), indent=1))
