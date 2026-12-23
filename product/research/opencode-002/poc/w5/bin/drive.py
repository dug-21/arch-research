#!/usr/bin/env python3
"""opencode-002 W5 driver: one shakedown arm. usage: drive.py <harness:claude|opencode> <model> <runid> <armdir> <outdir> [--port N]
Same PROMPT for every arm. Scrubbed env (env -i) + the testplatform bundle in env only (never on disk in the arm,
never printed). Records wall time, raw event stream, session exports, descendant env names, and plugin ledger."""
import argparse, glob, json, os, re, signal, subprocess, sys, threading, time
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument("harness"); ap.add_argument("model"); ap.add_argument("runid")
ap.add_argument("arm"); ap.add_argument("out"); ap.add_argument("--port", default="4951"); ap.add_argument("--timeout", type=int, default=3600)
a = ap.parse_args()
arm, out = os.path.abspath(a.arm), os.path.abspath(a.out); os.makedirs(out, exist_ok=True)
subprocess.run([sys.executable, os.path.join(W, "bin/arm.py"), arm, a.runid, a.harness, a.model], check=True)
PROMPT = open(os.path.join(W, "protocol/PROMPT.txt")).read().replace("{RUNID}", a.runid).replace("{ARM}", arm)
BUNDLE = open(os.path.expanduser("~/.unimatrix/testplatform/host.bundle")).read().strip()
H = os.environ["HOME"]
ENV = {"HOME": H, "USER": "vscode", "LANG": "C.UTF-8", "TERM": "dumb",
       "PATH": f"/usr/local/python/current/bin:{H}/.opencode/bin:{H}/.local/bin:/usr/local/share/nvm/versions/node/v26.14.0/bin:/usr/local/bin:/usr/bin:/bin",
       "UNIMATRIX_BUNDLE": BUNDLE, "UNIMATRIX_PROJECT_ROOT": arm}
meta = {"curator_id": os.environ.get("W5_CURATOR_ID", "factory-curator"), "harness": a.harness, "model": a.model, "runid": a.runid, "arm": arm, "prompt": PROMPT}
env_seen, stop = {}, threading.Event()
def watch(root):
    pat = re.compile(r"^(ANTHROPIC_|CLAUDE_CONFIG_DIR|CLAUDE_CODE_|CLAUDECODE|OPENAI_|UNIMATRIX_)")
    while not stop.is_set():
        procs = {}
        for d in glob.glob("/proc/[0-9]*"):
            try: procs[int(d[6:])] = int(open(d + "/stat").read().rsplit(")", 1)[1].split()[1])
            except Exception: pass
        for pid in procs:
            x, h = pid, 0
            while x in procs and x != root and h < 40: x, h = procs[x], h + 1
            if x != root or pid in env_seen: continue
            try:
                cmd = os.path.basename(open(f"/proc/{pid}/cmdline", "rb").read().split(b"\0")[0].decode())
                ev = open(f"/proc/{pid}/environ", "rb").read().split(b"\0")
            except Exception: continue
            names = {}
            for kv in ev:
                k, _, v = kv.decode(errors="replace").partition("=")
                if pat.match(k): names[k] = v if k in ("CLAUDE_CODE_ENTRYPOINT", "UNIMATRIX_PROJECT_ROOT") else f"<set,len={len(v)}>"
            env_seen[pid] = {"cmd": cmd, "env": names}
        time.sleep(0.5)
T0 = time.time(); meta["started"] = T0
if a.harness == "claude":
    cmd = ["claude", "-p", "--agent", "research-leader", "--model", a.model, "--strict-mcp-config", "--mcp-config",
           os.path.join(arm, ".mcp.json"), "--setting-sources", "project", "--dangerously-skip-permissions",
           "--output-format", "stream-json", "--verbose", PROMPT]
    p = subprocess.Popen(cmd, cwd=arm, env=ENV, stdout=open(os.path.join(out, "run.events.jsonl"), "w"),
                         stderr=open(os.path.join(out, "run.stderr"), "w"), start_new_session=True)
    th = threading.Thread(target=watch, args=(p.pid,), daemon=True); th.start()
    try: rc = p.wait(a.timeout)
    except subprocess.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL); rc = "timeout"
    meta.update(rc=rc, secs=round(time.time() - T0, 1))
else:
    OC = f"{H}/.opencode/bin/opencode"; url = f"http://127.0.0.1:{a.port}"
    senv = dict(ENV, UMX_W5_LEDGER=os.path.join(out, "ledger.jsonl"), UMX_W5_MODE="on", UMX_W5_BOOT=str(int(T0)))
    log = open(os.path.join(out, "server.log"), "w")
    srv = subprocess.Popen([OC, "serve", "--hostname", "127.0.0.1", "--port", a.port, "--log-level", "info", "--print-logs"],
                           cwd=arm, env=senv, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    pw = None
    for _ in range(120):
        time.sleep(0.5); t = open(log.name).read(); m = re.search(r"server password (\S+)", t)
        if m and "listening" in t: pw = m.group(1); break
    if not pw: os.killpg(srv.pid, signal.SIGTERM); raise SystemExit("server did not start")
    CENV = dict(ENV, OPENCODE_PASSWORD=pw)
    th = threading.Thread(target=watch, args=(srv.pid,), daemon=True); th.start()
    api = lambda *x, timeout=900: subprocess.run([OC, "api", "--server", url, *x], cwd=arm, env=CENV, capture_output=True, text=True, timeout=timeout)
    try:
        try:
            r = subprocess.run([OC, "run", "--server", url, "--archived", "--auto", "--format", "json", "--agent", "research-leader",
                                "-m", a.model, PROMPT], cwd=arm, env=CENV, capture_output=True, text=True, timeout=a.timeout)
            open(os.path.join(out, "run.events.jsonl"), "w").write(r.stdout); open(os.path.join(out, "run.stderr"), "w").write(r.stderr)
            rc, so = r.returncode, r.stdout
        except subprocess.TimeoutExpired as e:
            rc, so = "timeout", (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
            open(os.path.join(out, "run.events.jsonl"), "w").write(so)
        meta.update(rc=rc, secs=round(time.time() - T0, 1))
        evs = [json.loads(l) for l in so.splitlines() if l.strip().startswith("{")]
        root = next((x.get("sessionID") for x in evs if x.get("sessionID")), None); meta["root"] = root
        todo, seen, sess = [root] if root else [], set(), {}
        while todo:
            sid = todo.pop(0)
            if sid in seen: continue
            seen.add(sid)
            api("experimental.session.wait", "--param", f"sessionID={sid}", timeout=600)
            e = api("experimental.session.export", "--param", f"sessionID={sid}")
            open(os.path.join(out, f"export-{sid}.json"), "w").write(e.stdout if e.returncode == 0 else e.stderr)
            g = api("session.get", "--param", f"sessionID={sid}")
            sess[sid] = json.loads(g.stdout) if g.returncode == 0 and g.stdout.strip().startswith("{") else {"error": g.stdout[:300]}
            todo += sorted(set(re.findall(r'"(ses_[A-Za-z0-9]+)"', e.stdout)) - seen)
        meta["sessions"] = sess
        time.sleep(5)  # let queued hook-client calls drain
    finally:
        os.killpg(srv.pid, signal.SIGTERM)
        try: srv.wait(15)
        except subprocess.TimeoutExpired: os.killpg(srv.pid, signal.SIGKILL)
stop.set()
meta["env_descendants"] = list(env_seen.values()); meta["finished"] = time.time()
for f in ("RUN-SUMMARY.json", "gate/gate.json", "work/mint.py", "work/out/register-ids.json", "work/out/rejects.json"):
    s = os.path.join(arm, f)
    if os.path.isfile(s):
        d = os.path.join(out, "arm", f); os.makedirs(os.path.dirname(d), exist_ok=True); open(d, "wb").write(open(s, "rb").read())
json.dump(meta, open(os.path.join(out, "meta.json"), "w"), indent=1)
print("done", a.harness, a.model, "rc", meta.get("rc"), meta.get("secs"), "s")
