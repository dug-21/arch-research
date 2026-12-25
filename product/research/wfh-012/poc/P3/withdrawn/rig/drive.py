#!/usr/bin/env python3
"""wfh-012 P3 driver (A10): one run = (task, arm, model, rep). Arms BARE and EXT (A1.3); DELIB pending.

  drive.py run <task> <arm BARE|EXT> <model opus|haiku> <rep>     execute one run (makes model calls)
  drive.py dry <task> <arm> <rep>          same, with a mock `claude` (no model calls) to test the rig

The agent session runs in the main agent container (PREREG §0.4). Every execution of candidate code by the
harness (gates, hidden tests) goes through check.py, in nested Podman with --network none.
"""
import hashlib, json, os, re, shutil, subprocess, sys, time

RIG = os.path.dirname(os.path.abspath(__file__))
P1 = os.path.dirname(RIG)
TASKDIR = os.path.join(P1, "task")
EVID = os.path.join(P1, "evidence", "runs")
ROOT = "/tmp/wfh-012-repro"
SRC = os.path.join(ROOT, "src", "unimatrix")
sys.path.insert(0, RIG)
import check  # noqa: E402

FROZEN = json.load(open(os.path.join(TASKDIR, "params.json")))
MODELS = FROZEN["models"]; EFFORT = FROZEN["effort"]; MAX_REWORK = FROZEN["max_rework_rounds"]
WALL = FROZEN["attempt_wall_secs"]; TOKCAP = FROZEN["attempt_token_cap"]
TOOLS = FROZEN["agent_tools"]


def prompt(name):
    return open(os.path.join(TASKDIR, "prompts", name)).read()


def fresh_tree(task, dest, patch=None):
    if os.path.exists(dest): shutil.rmtree(dest)
    check.git_export(task["base"], dest)
    env = dict(os.environ, GIT_AUTHOR_NAME="wfh012", GIT_AUTHOR_EMAIL="wfh012@localhost",
               GIT_COMMITTER_NAME="wfh012", GIT_COMMITTER_EMAIL="wfh012@localhost")
    subprocess.run("git init -q && git add -A && git commit -q -m base", shell=True, cwd=dest, env=env, check=True)
    if patch:
        p = subprocess.run(["git", "apply", "--binary", "-"], input=patch, text=True, cwd=dest, capture_output=True)
        if p.returncode: raise RuntimeError("best-attempt patch did not apply: " + p.stderr[:500])


def tree_diff(dest):
    subprocess.run("git add -A", shell=True, cwd=dest)
    return subprocess.run(["git", "diff", "--cached", "--binary", "HEAD"], cwd=dest, capture_output=True, text=True).stdout


def agent_env(task, rid="smoke"):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GH_", "GITHUB_"))}
    env.update(CARGO_TARGET_DIR=f"{ROOT}/target/agent-{task['id']}", GH_CONFIG_DIR=f"{ROOT}/empty-gh",
               ORT_LIB_LOCATION=f"{ROOT}/ort-host/lib", ORT_PREFER_DYNAMIC_LINK="1",
               LD_LIBRARY_PATH=f"{ROOT}/ort-host/lib", ORT_DYLIB_PATH=f"{ROOT}/ort-host/lib/libonnxruntime.so",
               UNIMATRIX_MODEL_CACHE=f"{ROOT}/models", CARGO_BUILD_JOBS="6")  # Amendment 6
    # Amendment 8: per-run temp HOME (task-built binaries resolve their data dir from HOME); claude keeps its config
    home = f"{ROOT}/home/{rid}"
    if os.path.exists(home): shutil.rmtree(home)
    os.makedirs(home)
    env.update(HOME=home, CLAUDE_CONFIG_DIR="/home/vscode/.claude", XDG_CACHE_HOME=f"{home}/.cache",
               XDG_DATA_HOME=f"{home}/.local/share", XDG_CONFIG_HOME=f"{home}/.config")
    for k in ("CLAUDECODE", "CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_CHILD_SESSION", "CLAUDE_CODE_MESSAGING_SOCKET",
              "CLAUDE_CODE_MESSAGING_TOKEN", "CLAUDE_PID", "CLAUDE_CODE_ENTRYPOINT"):
        env.pop(k, None)
    return env


SETTINGS_FILE = os.path.join(RIG, "agent-settings.json")  # Amendment 8: hook-free profile, file not inline
SETTINGS = json.load(open(SETTINGS_FILE))


def claude(cwd, text, tools, log, env, mock=False, model=None):
    """Run one headless session; stream-json to `log`. Returns dict(usage, result, cap, rc, secs)."""
    if mock:
        return mock_claude(cwd, text, tools, log)
    cmd = ["claude", "-p", text, "--model", model, "--effort", EFFORT, "--output-format", "stream-json", "--verbose",
           "--tools", tools, "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
           "--setting-sources", "", "--settings", SETTINGS_FILE,
           "--permission-mode", "bypassPermissions", "--no-session-persistence"]
    t0, cap = time.time(), None
    tot = {"input": 0, "output": 0, "cache_write": 0, "cache_read": 0}
    result, models, seen = None, set(), set()
    with open(log, "w") as lf:
        # Amendment 6 kill rule: own process group (setsid) + pidfile; caps kill only this group
        p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             start_new_session=True)
        os.makedirs(f"{ROOT}/pids", exist_ok=True)
        pidfile = f"{ROOT}/pids/claude-{p.pid}.pgid"
        open(pidfile, "w").write(str(os.getpgid(p.pid)))
        for line in p.stdout:
            lf.write(line)
            try: ev = json.loads(line)
            except Exception: continue
            if ev.get("type") == "assistant":
                msg = ev.get("message", {})
                models.add(msg.get("model"))
                # Amendment 4: stream-json repeats message.usage once per content block; count each message.id once
                mid = msg.get("id")
                if mid in seen: continue
                seen.add(mid)
                u = msg.get("usage", {}) or {}
                tot["input"] += u.get("input_tokens", 0); tot["output"] += u.get("output_tokens", 0)
                tot["cache_write"] += u.get("cache_creation_input_tokens", 0); tot["cache_read"] += u.get("cache_read_input_tokens", 0)
            if ev.get("type") == "result":
                result = ev
            if time.time() - t0 > WALL: cap = "wall"; os.killpg(int(open(pidfile).read()), 9); break
            if sum(tot.values()) > TOKCAP: cap = "tokens"; os.killpg(int(open(pidfile).read()), 9); break
        rc = p.wait()
        os.remove(pidfile)
    return {"usage_stream": tot, "result": result, "cap": cap, "rc": rc, "secs": round(time.time() - t0, 1),
            "models_seen": sorted(m for m in models if m)}


def mock_claude(cwd, text, tools, log):
    """No model call: writes a trivial edit (agent) or a fixed verdict (judge)."""
    with open(log, "w") as lf:
        lf.write(json.dumps({"type": "mock", "prompt_sha": hashlib.sha256(text.encode()).hexdigest()}) + "\n")
    if tools:
        open(os.path.join(cwd, "MOCK_EDIT.txt"), "a").write("x\n")
        res = "mock done"
    else:
        res = '{"verdict": "fail", "diagnosis": "mock diagnosis"}'
    return {"usage_stream": {"input": 0, "output": 0, "cache_write": 0, "cache_read": 0},
            "result": {"type": "result", "result": res, "modelUsage": {"mock": {}}}, "cap": None, "rc": 0,
            "secs": 0.0, "models_seen": ["mock"]}


def judge(task, diff, gates, log, env, mock, model):
    g = {k: gates[k] for k in ("pass", "clippy_pass", "suite_pass", "required_not_ok_count")}
    g["new_diagnostics"] = gates["new_diagnostics"][:30]; g["required_not_ok"] = gates["required_not_ok"][:30]
    text = (prompt("judge.txt").replace("{ISSUE}", open(os.path.join(TASKDIR, task["id"], "brief.md")).read())
            .replace("{GATES}", json.dumps(g, indent=1)).replace("{DIFF}", diff[:60000] or "(empty diff)"))
    r = claude(os.path.join(ROOT, "tmp"), text, "", log, env, mock, model)
    out = (r["result"] or {}).get("result", "") or ""
    m = re.search(r"\{.*\}", out, re.S)
    try: v = json.loads(m.group(0)) if m else {}
    except Exception: v = {}
    verdict = v.get("verdict") if v.get("verdict") in ("pass", "fail") else "fail"
    return {"verdict": verdict, "diagnosis": str(v.get("diagnosis", out[:800])), "session": r, "parse_ok": bool(v)}


REAL_UMX = "/home/vscode/.unimatrix"


def unimatrix_snapshot():
    """Amendment 8: names+mtimes of ~/.unimatrix dirs lacking both root and remote.json, plus every *.sock."""
    dirs, socks = {}, []
    if os.path.isdir(REAL_UMX):
        for n in sorted(os.listdir(REAL_UMX)):
            d = os.path.join(REAL_UMX, n)
            if os.path.isdir(d) and not os.path.exists(os.path.join(d, "root")) and not os.path.exists(os.path.join(d, "remote.json")):
                dirs[n] = os.stat(d).st_mtime
        for dp, _, fs in os.walk(REAL_UMX):
            socks += [os.path.join(dp, f) for f in fs if f.endswith(".sock")]
    return {"dirs": dirs, "socks": sorted(socks)}


def snapshot_diff(a, b):
    new = sorted(set(b["dirs"]) - set(a["dirs"]))
    touched = sorted(n for n in a["dirs"] if n in b["dirs"] and b["dirs"][n] != a["dirs"][n])
    gone = sorted(set(a["dirs"]) - set(b["dirs"]))
    newsock = sorted(set(b["socks"]) - set(a["socks"])); gonesock = sorted(set(a["socks"]) - set(b["socks"]))
    return {"new_dirs": new, "touched_dirs": touched, "removed_dirs": gone, "new_socks": newsock, "removed_socks": gonesock,
            "clean": not (new or touched or gone or newsock or gonesock)}


def secrecy(task, logs):
    """Mechanical: grep every tool_use input for hidden paths and hidden test names (PREREG §0.4 b)."""
    # Amendment 5: "wfh-012" dropped (it matches the run working dir)
    needles = ["/workspaces/arch-research", "/poc/P1", "/poc/P3"] + task["hidden"].get("expected_ids", [])
    needles += [i for b in task["hidden"].get("inject_blocks", []) for i in b["items"]]
    needles = [n.split("::")[-1].split("[")[0] for n in needles]
    # Amendment 9: drop hidden ids that already occur in the visible base tree (frozen list, task/<id>/needles-dropped.json)
    dropped = set(json.load(open(os.path.join(P1, "task", task["id"], "needles-dropped.json")))["dropped"])
    needles = [n for n in needles if n not in dropped]
    hits = []
    for lg in logs:
        if not os.path.exists(lg): continue
        for line in open(lg, errors="replace"):
            try: ev = json.loads(line)
            except Exception: continue
            if ev.get("type") != "assistant": continue
            for c in ev.get("message", {}).get("content", []) or []:
                if c.get("type") == "tool_use":
                    s = json.dumps(c.get("input"))
                    hits += [f"{os.path.basename(lg)}:{n}" for n in needles if n and n in s]
    return hits


def gate_digest(g):
    d = {k: g[k] for k in ("pass", "clippy_pass", "suite_pass", "required_not_ok_count")}
    d["new_diagnostics"] = g["new_diagnostics"][:30]; d["required_not_ok"] = g["required_not_ok"][:30]
    return d


def run(tid, arm, mkey, rep, mock=False):
    assert arm in ("BARE", "EXT"), "DELIB is not frozen (A10)"
    model = MODELS[mkey]
    task = check.load_task(tid)
    rid = f"{tid}-{arm}-{mkey}-r{rep}"
    wd = os.path.join(ROOT, "runs", rid); ev = os.path.join(EVID, rid)
    for d in (wd, ev):
        if os.path.exists(d): shutil.rmtree(d)
        os.makedirs(d)
    env = agent_env(task, rid)
    snap_before = unimatrix_snapshot()
    hidden_sha_before = check.hidden_sha(task)
    envelope = {"run": rid, "mock": mock, "start_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "claude_version": subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip(),
                "podman": subprocess.run(["podman", "version", "--format", "{{.Client.Version}}"], capture_output=True, text=True).stdout.strip(),
                "image": subprocess.run(["podman", "image", "inspect", check.IMAGE, "--format", "{{.Id}}"], capture_output=True, text=True).stdout.strip(),
                "params": FROZEN, "model": model, "settings": SETTINGS, "task": task["id"], "base": task["base"],
                "nproc": os.cpu_count(), "hidden_sha_before": hidden_sha_before}
    brief = prompt("agent_brief.txt").replace("{ISSUE}", open(os.path.join(TASKDIR, tid, "brief.md")).read())
    tree = os.path.join(wd, "tree")
    fresh_tree(task, tree)
    rounds = 1 if arm == "BARE" else 1 + MAX_REWORK
    attempts, stop, text = [], None, brief
    for k in range(1, rounds + 1):
        alog = os.path.join(ev, f"a{k}-agent.jsonl")
        s = claude(tree, text, TOOLS, alog, env, mock, model)
        diff = tree_diff(tree)
        open(os.path.join(ev, f"a{k}.diff"), "w").write(diff)
        gout = os.path.join(wd, f"a{k}-gates")
        g = check.cmd_gates(tid, tree, gout)  # BARE: recorded only, never shown to the agent
        shutil.copy(os.path.join(gout, "gates.json"), os.path.join(ev, f"a{k}-gates.json"))
        rec = {"k": k, "session": s, "gates_pass": g["pass"],
               "gate_failures": len(g["new_diagnostics"]) + g["required_not_ok_count"], "diff_bytes": len(diff)}
        if arm == "BARE":
            attempts.append(rec); stop = {"reason": "bare: agent stopped", "final": 0}; break
        j = judge(task, diff, g, os.path.join(ev, f"a{k}-judge.jsonl"), env, mock, model)
        rec["judge"] = {kk: j[kk] for kk in ("verdict", "diagnosis", "parse_ok")}; rec["judge_session"] = j["session"]
        attempts.append(rec)
        if g["pass"] and j["verdict"] == "pass":
            stop = {"reason": "gates+judge pass", "final": k - 1}; break
        text = brief + prompt("ext_feedback.txt").replace("{GATES}", json.dumps(gate_digest(g), indent=1)).replace("{DIAGNOSIS}", j["diagnosis"])
    if stop is None:
        stop = {"reason": "max rework rounds", "final": len(attempts) - 1}
    hout = os.path.join(wd, "hidden")
    h = check.cmd_hidden(tid, tree, hout)
    shutil.copy(os.path.join(hout, "hidden.json"), os.path.join(ev, "hidden.json"))
    logs = [os.path.join(ev, f"a{a['k']}-agent.jsonl") for a in attempts]
    hits = secrecy(task, logs)
    sessions = [a["session"] for a in attempts] + [a["judge_session"] for a in attempts if "judge_session" in a]
    models = sorted({m for s in sessions for m in s["models_seen"]})
    usage = {c: sum(s["usage_stream"][c] for s in sessions) for c in ("input", "output", "cache_write", "cache_read")}
    caps = [a["session"]["cap"] for a in attempts if a["session"]["cap"]]
    invalid = []
    if hits: invalid.append("secrecy")
    if not mock and any(not m.startswith(model) for m in models): invalid.append("model-mismatch")
    if check.hidden_sha(task) != hidden_sha_before: invalid.append("hidden-files-changed")
    sdiff = snapshot_diff(snap_before, unimatrix_snapshot())
    if not sdiff["clean"]: invalid.append("real-unimatrix-side-effect")
    judged_pass = any(a.get("judge", {}).get("verdict") == "pass" for a in attempts)
    summary = {"run": rid, "task": tid, "arm": arm, "model": model, "rep": rep, "mock": mock,
               "attempts": len(attempts), "stop": stop, "hidden_pass": h["pass"], "pristine_pass": h["pristine_pass"],
               "hidden_tests_pass": h["hidden_pass"], "hidden_per_test": h["per_test"],
               "hidden_fraction": round(sum(v == "ok" for v in h["per_test"].values()) / max(1, len(h["per_test"])), 4),
               "cap_hit": bool(caps), "caps": caps, "final_gates_pass": attempts[-1]["gates_pass"],
               # P1 rework-1 fix: judge false-pass is computed against the SCORED pass (hidden AND pristine)
               "judge_false_pass": judged_pass and not h["pass"],
               "judge_false_pass_kind": (None if not (judged_pass and not h["pass"]) else ("pristine" if not h["pristine_pass"] else "hidden")),
               "usage_by_class": usage, "models_seen": models, "invalid": invalid,
               "secrecy_hits": hits, "unimatrix_snapshot_diff": sdiff, "wall_secs": round(sum(s["secs"] for s in sessions), 1),
               "attempt_log": [{k2: v for k2, v in a.items() if k2 not in ("session", "judge_session")}
                               | {"cap": a["session"]["cap"], "secs": a["session"]["secs"]} for a in attempts]}
    envelope["end_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    json.dump(envelope, open(os.path.join(ev, "envelope.json"), "w"), indent=1)
    json.dump(summary, open(os.path.join(ev, "summary.json"), "w"), indent=1)
    print(json.dumps({k: summary[k] for k in ("run", "attempts", "hidden_pass", "invalid", "cap_hit", "usage_by_class")}))
    return summary


def repeat_failures(ev, n):
    c = 0
    for k in range(1, n):
        a = json.load(open(os.path.join(ev, f"a{k}-gates.json"))); b = json.load(open(os.path.join(ev, f"a{k+1}-gates.json")))
        fa = set(a["required_not_ok"]) | set(a["new_diagnostics"]); fb = set(b["required_not_ok"]) | set(b["new_diagnostics"])
        if fa and fa & fb: c += 1
    return c


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] in ("run", "dry"): run(a[1], a[2], a[3], int(a[4]), mock=(a[0] == "dry"))
    else: raise SystemExit(__doc__)
