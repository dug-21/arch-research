#!/usr/bin/env python3
"""opencode-002 W3 LOCAL-path driver, derived from frozen drive.py. Differences only: project-local/ (frozen
w3-trace.js + w3l-http.js wire plugin), provider block copied verbatim from the owner's opencode.json, Ollama
/api/version + /api/ps envelope captured before and after the arm, 1800 s run timeout.
opencode-002 W3 driver: one arm = (P, L, S models, optional leader override, guard mode).
Starts a private scrubbed OpenCode v2.6.7 server, runs `opencode run --agent w3-primary -m P "Begin."`,
then exports the primary and every descendant session (recursively) and saves raw evidence.

usage: drive.py <outdir> <P> <L> <S> [--override MODEL] [--guard off|enforce] [--allow a,b] [--port N]
"""
import argparse, glob, hashlib, json, os, re, signal, subprocess, sys, threading, time

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(W, "bin"))
import agents  # noqa: E402

OWNER_CFG = os.environ.get("W3L_OWNER_CFG", "/workspaces/arch-research/opencode.json")
OC = os.path.expanduser("~/.opencode/bin/opencode")
PROJECT = os.path.join(W, "project-local")
CLAUDE_PROJ = os.path.expanduser("~/.claude/projects/" + PROJECT.replace("/", "-").replace(".", "-"))

ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("P"); ap.add_argument("L"); ap.add_argument("S")
ap.add_argument("--override"); ap.add_argument("--guard", default="off"); ap.add_argument("--allow", default="")
ap.add_argument("--port", default="4931"); ap.add_argument("--depth", type=int)
a = ap.parse_args()
out = os.path.abspath(a.out)
os.makedirs(out, exist_ok=True)
url = f"http://127.0.0.1:{a.port}"
cfg = agents.config(a.P, a.L, a.S, override=a.override, subagent_depth=a.depth)
cfg["provider"] = json.load(open(OWNER_CFG))["provider"]  # verbatim, owner-configured local path
cfg_text = json.dumps(cfg, indent=1)
open(os.path.join(PROJECT, "opencode.json"), "w").write(cfg_text)
open(os.path.join(out, "opencode.json"), "w").write(cfg_text)
T0 = time.time()


def ollama():
    """Effective envelope from the Ollama server itself (read-only GETs): version, loaded models, digest, ctx."""
    import urllib.request
    base = cfg["provider"]["ollama"]["options"]["baseURL"].rsplit("/v1", 1)[0]
    out = {}
    for k, path in (("version", "/api/version"), ("ps", "/api/ps")):
        try:
            out[k] = json.loads(urllib.request.urlopen(base + path, timeout=10).read())
        except Exception as e:
            out[k] = {"error": str(e)}
    return out


meta = {"assigned": {"w3-primary": a.P, "w3-leader": a.L, "w3-spec": a.S}, "override": a.override,
        "guard": a.guard, "subagent_depth": a.depth, "allow": a.allow, "config_sha256": hashlib.sha256(cfg_text.encode()).hexdigest(),
        "agents_py_sha256": hashlib.sha256(open(os.path.join(W, "bin", "agents.py"), "rb").read()).hexdigest(),
        "plugin_sha256": hashlib.sha256(open(os.path.join(PROJECT, ".opencode/plugins/w3-trace.js"), "rb").read()).hexdigest(),
        "started": T0, "provider_sha256": hashlib.sha256(json.dumps(cfg["provider"], sort_keys=True).encode()).hexdigest(),
        "http_plugin_sha256": hashlib.sha256(open(os.path.join(PROJECT, ".opencode/plugins/w3l-http.js"), "rb").read()).hexdigest(),
        "ollama_before": ollama()}

log = open(os.path.join(out, "server.log"), "w")
srv = subprocess.Popen([os.path.join(W, "bin", "serve_local.sh"), a.port, out, a.guard, a.allow], stdout=log,
                       stderr=subprocess.STDOUT, start_new_session=True)
pw = None
for _ in range(60):
    time.sleep(0.5)
    txt = open(log.name).read()
    m = re.search(r"server password (\S+)", txt)
    if m and "listening" in txt:
        pw = m.group(1); break
if not pw:
    raise SystemExit("server did not start")
ENV = dict(os.environ, OPENCODE_PASSWORD=pw)

env_seen, stop_env = {}, threading.Event()


def env_watch(root_pid):
    watch = re.compile(r"^(ANTHROPIC_|CLAUDE_CONFIG_DIR|CLAUDE_CODE_|CLAUDECODE|OPENAI_|W3_)")
    safe = {"CLAUDE_CODE_ENTRYPOINT", "W3_GUARD"}
    while not stop_env.is_set():
        procs = {}
        for d in glob.glob("/proc/[0-9]*"):
            try:
                procs[int(d[6:])] = int(open(d + "/stat").read().rsplit(")", 1)[1].split()[1])
            except Exception:
                pass
        for pid in procs:
            x, hops = pid, 0
            while x in procs and x != root_pid and hops < 30:
                x, hops = procs[x], hops + 1
            if x != root_pid or pid in env_seen:
                continue
            try:
                cmd = open(f"/proc/{pid}/cmdline", "rb").read().split(b"\0")[0].decode()
                envs = open(f"/proc/{pid}/environ", "rb").read().split(b"\0")
            except Exception:
                continue
            names = {}
            for kv in envs:
                k, _, v = kv.decode(errors="replace").partition("=")
                if watch.match(k):
                    names[k] = v if k in safe else "<set,len=%d>" % len(v)
            env_seen[pid] = {"cmd": os.path.basename(cmd), "env": names}
        time.sleep(0.3)


def api(*args, timeout=600):
    r = subprocess.run([OC, "api", "--server", url, *args], cwd=PROJECT, env=ENV, capture_output=True, text=True,
                       timeout=timeout)
    return r.returncode, r.stdout, r.stderr


th = threading.Thread(target=env_watch, args=(srv.pid,), daemon=True); th.start()
try:
    t = time.time()
    r = subprocess.run([OC, "run", "--server", url, "--archived", "--format", "json", "--agent", "w3-primary",
                        "-m", a.P, "Begin."], cwd=PROJECT, env=ENV, capture_output=True, text=True, timeout=1800)
    open(os.path.join(out, "run.events.jsonl"), "w").write(r.stdout)
    open(os.path.join(out, "run.stderr"), "w").write(r.stderr)
    evs = [json.loads(l) for l in r.stdout.splitlines() if l.strip().startswith("{")]
    root = next((x.get("sessionID") for x in evs if x.get("sessionID")), None)
    meta.update(rc=r.returncode, root=root, secs=round(time.time() - t, 1))
    print("run rc", r.returncode, "root", root, meta["secs"], "s", flush=True)
    # walk descendants: any ses_ id in an export that is not yet seen is exported and its parentID checked
    todo, seen, sessions = [root] if root else [], set(), {}
    while todo:
        sid = todo.pop(0)
        if sid in seen:
            continue
        seen.add(sid)
        api("experimental.session.wait", "--param", f"sessionID={sid}", timeout=900)
        rc, so, se = api("experimental.session.export", "--param", f"sessionID={sid}")
        open(os.path.join(out, f"export-{sid}.json"), "w").write(so if rc == 0 else se)
        rc2, so2, _ = api("session.get", "--param", f"sessionID={sid}")
        sessions[sid] = json.loads(so2) if rc2 == 0 and so2.strip().startswith("{") else {"error": so2}
        todo += sorted(set(re.findall(r'"(ses_[A-Za-z0-9]+)"', so)) - seen)
    meta["sessions"] = sessions
finally:
    os.killpg(srv.pid, signal.SIGTERM)
    try:
        srv.wait(15)
    except subprocess.TimeoutExpired:
        os.killpg(srv.pid, signal.SIGKILL)
    stop_env.set()

meta["env_descendants"] = list(env_seen.values())
keep = []
for f in glob.glob(CLAUDE_PROJ + "/**/*.jsonl", recursive=True):
    if os.path.getmtime(f) < T0:
        continue
    for line in open(f):
        d = json.loads(line)
        if d.get("type") in ("user", "assistant", "api-request-route"):
            m = d.get("message") or {}
            keep.append({"file": os.path.basename(f), "claudeSession": d.get("sessionId"), "type": d.get("type"),
                         "entrypoint": d.get("entrypoint"), "credential": d.get("credential"),
                         "provider": d.get("provider"), "model": m.get("model"), "role": m.get("role"),
                         "content": m.get("content")})
with open(os.path.join(out, "claude-subprocess-transcript.filtered.jsonl"), "w") as fh:
    for k in keep:
        fh.write(json.dumps(k) + "\n")
meta["ollama_after"] = ollama()
meta["finished"] = time.time()
json.dump(meta, open(os.path.join(out, "meta.json"), "w"), indent=1)
print("done", out)
