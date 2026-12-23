#!/usr/bin/env python3
"""opencode-002 W2 driver: one arm = (model, mode). Runs the 4 cases against a private
OpenCode v2.6.7 server with the unimatrix-w2-inject plugin, and saves raw evidence.

usage: drive.py <model> <on|off> <outdir> [port]
Cases: A admission (S1 first prompt) -> D post-compaction (manual compact on S1, then prompt)
       -> B first child (S2 spawns one subagent) -> server restart -> C resume (S1 in new boot).
"""
import json, os, re, signal, subprocess, sys, threading, time, glob

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OC = os.path.expanduser("~/.opencode/bin/opencode")
PROJECT = os.path.join(W, "project")
CLAUDE_PROJ = os.path.expanduser("~/.claude/projects/" + PROJECT.replace("/", "-").replace(".", "-"))

P_LIST = ("List every UNIMATRIX_CANARY value present in your context verbatim, one per line. "
          "If there is none, reply exactly NONE. Do not use tools.")
P_CHILD = ("Use the task tool exactly once to launch one subagent (general-purpose) with exactly this prompt: \""
           + P_LIST + "\" When it returns, reply with exactly 'CHILD SAID:' followed by the subagent's answer "
           "verbatim. Do not use any other tool.")

model, mode, out = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3])
port = sys.argv[4] if len(sys.argv) > 4 else "4918"
url = f"http://127.0.0.1:{port}"
os.makedirs(out, exist_ok=True)
T0 = time.time()
meta = {"model": model, "mode": mode, "binary": OC, "port": port, "started": T0, "cases": {}}


def start_server(tag):
    log = open(os.path.join(out, f"server-{tag}.log"), "w")
    p = subprocess.Popen([os.path.join(W, "bin", "serve.sh"), mode, port, out], stdout=log, stderr=subprocess.STDOUT,
                         start_new_session=True)
    for _ in range(60):
        time.sleep(0.5)
        txt = open(log.name).read()
        m = re.search(r"server password (\S+)", txt)
        if m and "listening" in txt:
            return p, m.group(1)
    raise SystemExit("server did not start")


def stop_server(p):
    os.killpg(p.pid, signal.SIGTERM)
    try:
        p.wait(15)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)


env_seen = {}
stop_env = threading.Event()


def env_watch(root_pid):
    """Record env var NAMES (and a few safe values) of every descendant of the server: W4 route guard."""
    watch = re.compile(r"^(ANTHROPIC_|CLAUDE_CONFIG_DIR|CLAUDE_CODE_|CLAUDECODE|OPENAI_|UMX_W2_)")
    safe_vals = {"CLAUDE_CODE_ENTRYPOINT", "UMX_W2_MODE"}
    while not stop_env.is_set():
        procs = {}
        for d in glob.glob("/proc/[0-9]*"):
            try:
                st = open(d + "/stat").read()
                ppid = int(st.rsplit(")", 1)[1].split()[1])
                procs[int(d[6:])] = ppid
            except Exception:
                pass
        for pid in procs:
            a, hops = pid, 0
            while a in procs and a != root_pid and hops < 30:
                a, hops = procs[a], hops + 1
            if a != root_pid or pid in env_seen:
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
                    names[k] = v if k in safe_vals else ("<set,len=%d>" % len(v))
            env_seen[pid] = {"cmd": os.path.basename(cmd), "env": names}
        time.sleep(0.3)


def run(tag, prompt, password, session=None, timeout=300):
    cmd = [OC, "run", "--server", url, "--archived", "--format", "json", "-m", model]
    if session:
        cmd += ["--session", session]
    cmd.append(prompt)
    e = dict(os.environ, OPENCODE_PASSWORD=password)
    t = time.time()
    r = subprocess.run(cmd, cwd=PROJECT, env=e, capture_output=True, text=True, timeout=timeout)
    open(os.path.join(out, f"{tag}.events.jsonl"), "w").write(r.stdout)
    open(os.path.join(out, f"{tag}.stderr"), "w").write(r.stderr)
    evs = [json.loads(l) for l in r.stdout.splitlines() if l.strip().startswith("{")]
    sid = next((x.get("sessionID") for x in evs if x.get("sessionID")), None)
    meta["cases"][tag] = {"rc": r.returncode, "session": sid, "secs": round(time.time() - t, 1)}
    print(tag, "rc", r.returncode, "session", sid, flush=True)
    return sid


def api(password, *args):
    e = dict(os.environ, OPENCODE_PASSWORD=password)
    r = subprocess.run([OC, "api", "--server", url, *args], cwd=PROJECT, env=e, capture_output=True, text=True,
                       timeout=600)
    return r.returncode, r.stdout, r.stderr


def export(password, sid, name):
    rc, so, se = api(password, "experimental.session.export", "--param", f"sessionID={sid}")
    open(os.path.join(out, f"export-{name}.json"), "w").write(so if rc == 0 else se)
    return so if rc == 0 else ""


srv, pw = start_server("boot1")
th = threading.Thread(target=env_watch, args=(srv.pid,), daemon=True)
th.start()
try:
    s1 = run("A-admission", P_LIST, pw)
    rc, so, se = api(pw, "session.compact", "--param", f"sessionID={s1}", "--data", "{}")
    open(os.path.join(out, "D-compact.response.txt"), "w").write(so + se)
    meta["cases"]["D-compact-call"] = {"rc": rc}
    api(pw, "experimental.session.wait", "--param", f"sessionID={s1}")
    run("D-postcompact", P_LIST, pw, session=s1)
    s2 = run("B-child", P_CHILD, pw, timeout=420)
    export(pw, s1, "S1-boot1")
    ex2 = export(pw, s2, "S2")
    kids = sorted(set(re.findall(r'"(ses_[A-Za-z0-9]+)"', ex2)) - {s2})
    for k in kids:
        export(pw, k, "S2-child-" + k)
    meta["child_candidates"] = kids
finally:
    stop_server(srv)
srv, pw = start_server("boot2")
try:
    run("C-resume", P_LIST, pw, session=s1)
    export(pw, s1, "S1-boot2")
finally:
    stop_server(srv)
    stop_env.set()

meta["env_descendants"] = list(env_seen.values())
# Claude-side request evidence: the Claude Code subprocess transcripts (filtered: no request blobs / account data).
keep = []
for f in glob.glob(CLAUDE_PROJ + "/**/*.jsonl", recursive=True):
    if os.path.getmtime(f) < T0:
        continue
    for line in open(f):
        d = json.loads(line)
        if d.get("type") in ("user", "assistant") or d.get("type") == "api-request-route":
            m = d.get("message") or {}
            keep.append({"file": os.path.basename(f), "type": d.get("type"), "entrypoint": d.get("entrypoint"),
                         "credential": d.get("credential"), "provider": d.get("provider"),
                         "model": m.get("model"), "role": m.get("role"), "content": m.get("content")})
if keep:
    with open(os.path.join(out, "claude-subprocess-transcript.filtered.jsonl"), "w") as fh:
        for k in keep:
            fh.write(json.dumps(k) + "\n")
meta["finished"] = time.time()
json.dump(meta, open(os.path.join(out, "meta.json"), "w"), indent=1)
print("done", out)
