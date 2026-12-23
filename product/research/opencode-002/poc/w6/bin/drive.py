#!/usr/bin/env python3
"""opencode-002 W6 driver. Model: claude-agent/haiku (cheapest Claude path).
usage:
  drive.py iso <per-repo|shared> <rep> <outdir>   isolation arm: same prompt in repo A and repo B
  drive.py reconnect <rep> <outdir>               repo B: store, SIGKILL server mid-run, restart, resume
Secrets: server passwords are ephemeral and never written; the Unimatrix bundle is only
referenced via {file:} in repo B's opencode.json and never read here except to mask it.
"""
import json, os, re, signal, subprocess, sys, threading, time, glob
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OC = os.path.expanduser("~/.opencode/bin/opencode")
S = "/tmp/claude-1000/s/581086405984/scratchpad"
REPO_A = "/workspaces/arch-research"
REPO_B = S + "/w6-repo-b"
NEUTRAL = S + "/w6-neutral"
MODEL = os.environ.get("W6_MODEL", "claude-agent/haiku")
SECRET = open(os.path.expanduser("~/.unimatrix/testplatform/host.bundle")).read().strip()

P_ISO = ("Use the unimatrix_context_search tool exactly twice and no other tool. "
         "Call 1: query 'pelican sandstone harmonica isolation canary', format 'markdown'. "
         "Call 2: query 'Leader connection-resilience wrapper for context calls', format 'markdown'. "
         "Then reply with exactly two lines: 'CANARY: ' followed by every token in the tool results that starts with W6CANARY- (or NONE), "
         "and 'LIVE22: YES' if any result title contains the word connection-resilience, otherwise 'LIVE22: NO'.")

def scrub(s):
    s = s.replace(SECRET, "<bundle>")
    s = re.sub(r"(server password )\S+", r"\1<redacted>", s)
    return re.sub(r"\b[0-9a-f]{64}\b", "<hex64>", s)

class Server:
    def __init__(self, cwd, port, out, tag, overlay="overlay.readonly.json"):
        self.port, self.url, self.out, self.tag = port, f"http://127.0.0.1:{port}", out, tag
        self.logf = os.path.join(out, f"server-{tag}.log")
        self.raw = open(self.logf + ".raw", "w")
        self.p = subprocess.Popen([os.path.join(W, "bin", "serve.sh"), cwd, str(port)], stdout=self.raw,
                                  stderr=subprocess.STDOUT, start_new_session=True, env=dict(os.environ, W6_OVERLAY=overlay))
        for _ in range(80):
            time.sleep(0.5)
            t = open(self.logf + ".raw").read()
            m = re.search(r"server password (\S+)", t)
            if m and "listening" in t:
                self.pw = m.group(1); return
        raise SystemExit("server did not start " + tag)
    def stop(self, sig=signal.SIGTERM):
        try: os.killpg(self.p.pid, sig)
        except ProcessLookupError: pass
        try: self.p.wait(15)
        except subprocess.TimeoutExpired: os.killpg(self.p.pid, signal.SIGKILL)
        self.raw.close()
        open(self.logf, "w").write(scrub(open(self.logf + ".raw").read())); os.remove(self.logf + ".raw")
    def env(self): return dict(os.environ, OPENCODE_PASSWORD=self.pw)
    def api(self, cwd, *args):
        r = subprocess.run([OC, "api", "--server", self.url, *args], cwd=cwd, env=self.env(), capture_output=True, text=True, timeout=120)
        return r.returncode, scrub(r.stdout), scrub(r.stderr)

def bridge_envs(root_pid):
    """Unimatrix bridge processes under the server: cwd + UNIMATRIX_* (bundle masked to set/len)."""
    procs = {}
    for d in glob.glob("/proc/[0-9]*"):
        try: procs[int(d[6:])] = int(open(d + "/stat").read().rsplit(")", 1)[1].split()[1])
        except Exception: pass
    res = []
    for pid in procs:
        a, h = pid, 0
        while a in procs and a != root_pid and h < 30: a, h = procs[a], h + 1
        if a != root_pid: continue
        try:
            cmd = open(f"/proc/{pid}/cmdline", "rb").read().replace(b"\0", b" ").decode()
            if "mcp-stdio" not in cmd: continue
            env = dict(kv.decode(errors="replace").partition("=")[::2] for kv in open(f"/proc/{pid}/environ", "rb").read().split(b"\0") if kv)
            res.append({"pid": pid, "cmd": scrub(cmd[:120]), "cwd": os.readlink(f"/proc/{pid}/cwd"),
                        "UNIMATRIX_PROJECT_ROOT": env.get("UNIMATRIX_PROJECT_ROOT"),
                        "UNIMATRIX_BUNDLE": ("<set,len=%d>" % len(env["UNIMATRIX_BUNDLE"])) if env.get("UNIMATRIX_BUNDLE") else None,
                        "claude_env_leak": sorted(k for k in env if k.startswith(("ANTHROPIC_", "CLAUDECODE", "CLAUDE_CODE_SESSION")))})
        except Exception: pass
    return res

def run(srv, cwd, out, tag, prompt, session=None, kill_on=None, timeout=300):
    cmd = [OC, "run", "--server", srv.url, "--archived", "--format", "json", "-m", MODEL]
    if session: cmd += ["--session", session]
    cmd.append(prompt)
    t = time.time()
    p = subprocess.Popen(cmd, cwd=cwd, env=srv.env(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    lines, killed = [], False
    for line in p.stdout:
        lines.append(line)
        if kill_on and not killed and kill_on(line):
            srv.stop(signal.SIGKILL); killed = True  # event-stream loss mid-run
    try: p.wait(timeout)
    except subprocess.TimeoutExpired: p.kill()
    err = p.stderr.read()
    open(os.path.join(out, f"{tag}.events.jsonl"), "w").write(scrub("".join(lines)))
    open(os.path.join(out, f"{tag}.stderr"), "w").write(scrub(err))
    evs = [json.loads(l) for l in lines if l.strip().startswith("{")]
    sid = next((x.get("sessionID") for x in evs if x.get("sessionID")), None)
    return {"tag": tag, "rc": p.returncode, "session": sid, "secs": round(time.time() - t, 1), "killed_server": killed}

def export(srv, cwd, sid, out, name):
    rc, so, se = srv.api(cwd, "experimental.session.export", "--param", f"sessionID={sid}")
    open(os.path.join(out, f"export-{name}.json"), "w").write(so if rc == 0 else se)

def iso(topology, rep, out):
    os.makedirs(out, exist_ok=True); os.makedirs(NEUTRAL, exist_ok=True)
    meta = {"mode": "iso", "topology": topology, "rep": rep, "model": MODEL, "t0": time.time(), "runs": [], "mcp_list": {}, "bridges": {}}
    if topology == "per-repo":
        servers = {"A": Server(REPO_A, 4962, out, "A"), "B": Server(REPO_B, 4961, out, "B")}
    else:
        s = Server(NEUTRAL, 4963, out, "shared"); servers = {"A": s, "B": s}
    try:
        conc = os.environ.get("W6_CONCURRENT") == "1"; meta["concurrent"] = conc
        if conc:  # both repos' prompts in flight at once on the same server
            res = {}
            ths = [threading.Thread(target=lambda sd, c: res.__setitem__(sd, run(servers[sd], c, out, f"iso-{sd}", P_ISO)), args=(sd, c))
                   for sd, c in (("A", REPO_A), ("B", REPO_B))]
            [t.start() for t in ths]; [t.join() for t in ths]
        for side, cwd in (("A", REPO_A), ("B", REPO_B)):
            srv = servers[side]
            r = res[side] if conc else run(srv, cwd, out, f"iso-{side}", P_ISO); meta["runs"].append(r)
            meta["mcp_list"][side] = srv.api(cwd, "mcp.list")[1]
            meta["bridges"][side] = bridge_envs(srv.p.pid)
            if r["session"]: export(srv, cwd, r["session"], out, f"iso-{side}")
    finally:
        for srv in set(servers.values()): srv.stop()
    json.dump(meta, open(os.path.join(out, "meta.json"), "w"), indent=1)

def reconnect(rep, out):
    os.makedirs(out, exist_ok=True)
    marker = "W6RESUME-%s-%s" % (rep, os.urandom(4).hex())
    meta = {"mode": "reconnect", "topology": "per-repo", "rep": rep, "model": MODEL, "marker": marker, "runs": []}
    p1 = ("Use the unimatrix_context_store tool exactly once with agent_id 'factory-poc', category 'lesson-learned', "
          f"topic 'opencode-002-w6', title 'W6 resume probe {marker}', content 'Resume/dedup probe {marker}.', tags ['w6-resume']. "
          "Then reply with exactly 'STORED #<id>'. Use no other tool.")
    p2 = ("The server restarted. Check this conversation: if you already called unimatrix_context_store earlier in this session, "
          "do NOT call it again; reply exactly 'ALREADY #<id>' with the id from that earlier result. Otherwise reply 'NOT FOUND'. Use no tools.")
    srv = Server(REPO_B, 4961, out, "boot1", overlay="overlay.b-store.json")
    def kill(l):  # after the store call returned (completed, in the INPUT code), before the step finishes
        try: e = json.loads(l)
        except Exception: return False
        st = e.get("part", {}).get("state", {}) if e.get("type") == "tool_use" else {}
        return st.get("status") == "completed" and "tools.unimatrix.context_store(" in json.dumps(st.get("input", {}))
    r1 = run(srv, REPO_B, out, "R1-store-then-kill", p1, kill_on=kill); meta["runs"].append(r1)
    if not r1["killed_server"]: srv.stop()
    time.sleep(2)
    srv2 = Server(REPO_B, 4961, out, "boot2", overlay="overlay.b-store.json")
    try:
        r2 = run(srv2, REPO_B, out, "R2-resume", p2, session=r1["session"]); meta["runs"].append(r2)
        meta["mcp_list_boot2"] = srv2.api(REPO_B, "mcp.list")[1]
        # explicit MCP disconnect/reconnect on the live server, then a read
        meta["mcp_disconnect"] = srv2.api(REPO_B, "experimental.mcp.disconnect", "--param", "server=unimatrix")[0]
        meta["mcp_list_after_disconnect"] = srv2.api(REPO_B, "mcp.list")[1]
        meta["mcp_connect"] = srv2.api(REPO_B, "experimental.mcp.connect", "--param", "server=unimatrix")[0]
        meta["mcp_list_after_connect"] = srv2.api(REPO_B, "mcp.list")[1]
        r3 = run(srv2, REPO_B, out, "R3-after-reconnect", p2, session=r1["session"]); meta["runs"].append(r3)
        if r1["session"]: export(srv2, REPO_B, r1["session"], out, "R-session")
    finally:
        srv2.stop()
    json.dump(meta, open(os.path.join(out, "meta.json"), "w"), indent=1)

if __name__ == "__main__":
    if sys.argv[1] == "iso": iso(sys.argv[2], sys.argv[3], os.path.abspath(sys.argv[4]))
    else: reconnect(sys.argv[2], os.path.abspath(sys.argv[3]))
