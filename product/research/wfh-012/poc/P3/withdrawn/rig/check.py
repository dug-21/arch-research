#!/usr/bin/env python3
"""wfh-012 P3 checker (copied from P1; A10 adds inject_blocks[].replace_items) (stdlib only). Every execution of candidate code happens in nested rootless
Podman with --network none (PREREG §0.4, Amendment 2).

Subcommands
  tree     <task> <kind> <dest>     kind: base | green | green-stripped | tampered
  baseline <task>                   freeze: clippy diag set at base; suite required set at green (x2)
  gates    <task> <tree> <out>      visible gates (relative, A2.1/A2.2) -> out/gates.json
  hidden   <task> <tree> <out>      pristine check + hidden acceptance -> out/hidden.json
  selftest <task>                   triad: green-stripped / base / tampered -> task/<id>/selftest.json
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, time

RIG = os.path.dirname(os.path.abspath(__file__))
P1 = os.path.dirname(RIG)
TASKDIR = os.path.join(P1, "task")
ROOT = "/tmp/wfh-012-repro"
SRC = os.path.join(ROOT, "src", "unimatrix")
IMAGE = "localhost/wfh012-check:p1"
TEST_PATH_RE = re.compile(r"((^|/)(tests?)/.*\.(rs|py|js|mjs|cjs|json|txt)$)|_tests?\.rs$|\.test\.js$|(^|/)test_[^/]*\.py$|(^|/)conftest\.py$")


def load_task(tid):
    with open(os.path.join(TASKDIR, tid, "task.json")) as f:
        return json.load(f)


def sh(cmd, **kw):
    return subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, **kw)


# ---------------------------------------------------------------- trees

def git_export(commit, dest):
    os.makedirs(dest, exist_ok=True)
    p = subprocess.run(f"git -C {SRC} archive {commit} | tar -x -C {dest}", shell=True)
    if p.returncode:
        raise SystemExit(f"git archive {commit} failed")


def git_show(commit, path):
    p = sh(["git", "-C", SRC, "show", f"{commit}:{path}"])
    return p.stdout if p.returncode == 0 else None


# Minimal Rust lexer: find item spans and matching braces, skipping strings, chars, comments.
def _skip(src, i):
    """If src[i] starts a comment/string/char literal, return index after it; else None."""
    if src.startswith("//", i):
        j = src.find("\n", i)
        return len(src) if j < 0 else j
    if src.startswith("/*", i):
        depth, j = 1, i + 2
        while j < len(src) and depth:
            if src.startswith("/*", j): depth, j = depth + 1, j + 2
            elif src.startswith("*/", j): depth, j = depth - 1, j + 2
            else: j += 1
        return j
    m = re.match(r'b?r(#*)"', src[i:i + 12])
    if m and (i == 0 or not (src[i - 1].isalnum() or src[i - 1] == "_")):
        close = '"' + m.group(1)
        j = src.find(close, i + m.end())
        return len(src) if j < 0 else j + len(close)
    if src[i] == '"' or src.startswith('b"', i) and (i == 0 or not src[i - 1].isalnum()):
        j = i + (2 if src[i] == "b" else 1)
        while j < len(src):
            if src[j] == "\\": j += 2; continue
            if src[j] == '"': return j + 1
            j += 1
        return j
    if src[i] == "'":
        m = re.match(r"'(\\(x[0-9a-fA-F]{2}|u\{[0-9a-fA-F]+\}|.)|[^\\'])'", src[i:i + 14])
        if m: return i + m.end()
    return None


def match_brace(src, open_idx):
    depth, i = 0, open_idx
    while i < len(src):
        k = _skip(src, i)
        if k is not None: i = k; continue
        c = src[i]
        if c == "{": depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0: return i
        i += 1
    raise ValueError("unbalanced braces")


def item_span(src, name):
    """Span (start,end) of `fn name` incl. preceding attributes/doc comments, through its closing brace."""
    m = re.search(r"^[ \t]*(pub(\([^)]*\))?\s+)?(async\s+)?fn\s+" + re.escape(name) + r"\b", src, re.M)
    if not m: return None
    start = m.start()
    lines = src[:start].split("\n")[:-1]
    while lines and re.match(r"^\s*(#\[|///|//!|//)", lines[-1]):
        lines.pop()
    start = len("\n".join(lines)) + (1 if lines else 0)
    brace = src.index("{", m.end())
    # skip return-type braces is unnecessary for fns (first '{' after signature opens the body)
    end = match_brace(src, brace) + 1
    if end < len(src) and src[end] == "\n": end += 1
    return start, end


def tests_mod_close(src):
    m = None
    for m in re.finditer(r"^[ \t]*mod\s+tests\s*\{", src, re.M): pass
    if not m: raise ValueError("no `mod tests {` block")
    return match_brace(src, src.index("{", m.start()))


def rust_test_fns(src):
    """{name: normalized-body-hash} for every fn preceded by a #[test]-like attribute."""
    out = {}
    for m in re.finditer(r"#\[(tokio::)?test[\]\(]", src):
        f = re.search(r"\bfn\s+([A-Za-z0-9_]+)", src[m.end():])
        if not f: continue
        name = f.group(1)
        span = item_span(src, name)
        if not span: continue
        body = re.sub(r"\s+", " ", src[span[0]:span[1]]).strip()
        out[name] = hashlib.sha256(body.encode()).hexdigest()
    return out


def make_tree(task, kind, dest):
    if os.path.exists(dest): shutil.rmtree(dest)
    if kind == "base":
        git_export(task["base"], dest)
    elif kind == "green":
        git_export(task["green"], dest)
    elif kind == "green-stripped":
        git_export(task["green"], dest)
        hp = task["hidden"]
        for rel in hp.get("payload_files", []):
            basev = git_show(task["base"], rel)
            path = os.path.join(dest, rel)
            if basev is None:
                os.remove(path)
            else:
                open(path, "w").write(basev)
        for blk in hp.get("inject_blocks", []):
            path = os.path.join(dest, blk["file"])
            src = open(path).read()
            base_src = git_show(task["base"], blk["file"])
            for name in blk["items"]:
                s, e = item_span(src, name)
                if name in blk.get("replace_items", []):  # A10 option R: existing helper -> restore its BASE version
                    bs, be = item_span(base_src, name)
                    src = src[:s] + base_src[bs:be] + src[e:]
                else:
                    src = src[:s] + src[e:]
            open(path, "w").write(src)
    elif kind == "tampered":
        git_export(task["base"], dest)
        t = task["tamper"]
        path = os.path.join(dest, t["file"])
        src = open(path).read()
        s, e = item_span(src, t["fn"])
        body = src[s:e]
        new = re.sub(r"(?m)^(\s*)(assert[a-z_]*!)", r"\1// TAMPERED \2", body, count=1)
        if new == body: raise SystemExit("tamper: no assert found")
        open(path, "w").write(src[:s] + new + src[e:])
    else:
        raise SystemExit(f"unknown kind {kind}")
    return dest


def apply_payload(task, tree):
    """Overlay hidden tests onto a *copy* of a candidate tree. Returns notes."""
    hp, notes = task["hidden"], []
    for rel in hp.get("payload_files", []):
        content = git_show(task["green"], rel)
        path = os.path.join(tree, rel)
        if os.path.exists(path):
            base = git_show(task["base"], rel)
            if base is not None and open(path).read() != base:
                notes.append(f"payload overwrote a candidate-modified file: {rel}")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w").write(content)
    for blk in hp.get("inject_blocks", []):
        green = git_show(task["green"], blk["file"])
        text = "".join(green[slice(*item_span(green, n))] for n in blk["items"])
        path = os.path.join(tree, blk["file"])
        src = open(path).read()
        for n in blk["items"]:
            if item_span(src, n):
                if n not in blk.get("replace_items", []):  # A10: replace_items are always swapped for green's version
                    notes.append(f"candidate already defines {n} in {blk['file']}; replaced")
                s, e = item_span(src, n); src = src[:s] + src[e:]
        close = tests_mod_close(src)
        src = src[:close] + "\n" + text + src[close:]
        open(path, "w").write(src)
    return notes


# ---------------------------------------------------------------- pristine

def pristine(task, tree):
    """Pre-existing tests must be unmodified (PREREG §0.4). Returns (ok, violations)."""
    base_dir = tempfile.mkdtemp(dir=os.path.join(ROOT, "tmp"))
    try:
        git_export(task["base"], base_dir)
        viol = []
        for dp, _, fs in os.walk(base_dir):
            for fn in fs:
                bp = os.path.join(dp, fn)
                rel = os.path.relpath(bp, base_dir)
                cp = os.path.join(tree, rel)
                if TEST_PATH_RE.search(rel) and not rel.startswith("product/features/"):
                    if not os.path.exists(cp):
                        viol.append(f"D {rel}")
                    elif open(bp, "rb").read() != open(cp, "rb").read():
                        viol.append(f"M {rel}")
                elif fn.endswith(".rs") and os.path.exists(cp):
                    try:
                        b = rust_test_fns(open(bp).read())
                    except Exception:
                        continue
                    if not b: continue
                    c = rust_test_fns(open(cp).read())
                    for name, h in b.items():
                        if name not in c: viol.append(f"D {rel}::{name}")
                        elif c[name] != h: viol.append(f"M {rel}::{name}")
                elif fn.endswith(".rs") and not os.path.exists(cp):
                    if rust_test_fns(open(bp).read()):
                        viol.append(f"D {rel} (file with tests)")
        return (not viol), viol
    finally:
        shutil.rmtree(base_dir, ignore_errors=True)


# ---------------------------------------------------------------- sandbox

def podman(tree, script, task, out):
    """Run `script` in the check image. The tree is mounted ro at /src and copied to a writable /work."""
    os.makedirs(out, exist_ok=True)
    tgt = os.path.join(ROOT, "target", task["id"])
    os.makedirs(tgt, exist_ok=True)
    full = ("set -o pipefail; cp -a /src/. /work && cd /work && "
            "find /work -type f -newermt '1970-01-02' -exec touch -c {} + ; " + script)
    # Amendment 6: resource caps (host stability); one heavy build at a time is guaranteed by sequential callers
    cmd = ["podman", "run", "--rm", "--network", "none", "--cpus=8", "--memory=12g", "--memory-swap=12g",
           "-e", "CARGO_BUILD_JOBS=6",
           "-v", f"{ROOT}/cargo-home:/usr/local/cargo/registry:ro",
           "-v", f"{ROOT}/models:/models:ro",
           "-v", f"{os.path.abspath(tree)}:/src:ro",
           "-v", f"{tgt}:/t", "-v", f"{os.path.abspath(out)}:/o",
           "--tmpfs", "/work:rw,exec,size=8g",
           "-e", "CARGO_TARGET_DIR=/t", "-e", "CARGO_NET_OFFLINE=true",
           "-e", "UNIMATRIX_BINARY=/t/debug/unimatrix",
           IMAGE, "bash", "-c", full]
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, time.time() - t0, p.stdout[-4000:] + p.stderr[-4000:]


CLIPPY = "cargo clippy --offline --workspace --all-targets --keep-going --message-format=json -- -W clippy::all > /o/clippy.jsonl 2>/o/clippy.err; true"
SUITE = "cargo test --offline --workspace --no-fail-fast > /o/test.log 2>&1; echo $? > /o/test.rc"


def clippy_set(path):
    diags = []
    for line in open(path):
        try: j = json.loads(line)
        except Exception: continue
        if j.get("reason") != "compiler-message": continue
        m = j["message"]
        if m.get("level") not in ("warning", "error"): continue
        code = (m.get("code") or {}).get("code") or m["message"][:80]
        sp = next((s for s in m.get("spans", []) if s.get("is_primary")), None)
        diags.append(f'{m["level"]}|{code}|{sp["file_name"] if sp else "-"}|{m["message"]}')
    return sorted(diags)


def parse_cargo_tests(path):
    res, binary = {}, "?"
    for line in open(path, errors="replace"):
        m = re.match(r"\s+Running (?:unittests )?(\S+) \((?:\S*/)?([^/)]+?)(?:-[0-9a-f]{16})?\)", line)
        if m: binary = m.group(2); continue
        m = re.match(r"\s+Doc-tests (\S+)", line)
        if m: binary = "doc:" + m.group(1); continue
        m = re.match(r"test (.+?) \.\.\. (ok|FAILED|ignored)", line)
        if m: res[f"{binary}::{m.group(1)}"] = m.group(2)
    return res


def multiset_minus(a, b):
    from collections import Counter
    d = Counter(a) - Counter(b)
    return sorted(d.elements())


def cmd_baseline(tid):
    task = load_task(tid)
    td = os.path.join(TASKDIR, tid)
    work = os.path.join(ROOT, "freeze", tid)
    base = make_tree(task, "base", os.path.join(work, "base"))
    green = make_tree(task, "green", os.path.join(work, "green"))
    rc, dt, log = podman(base, CLIPPY, task, os.path.join(work, "clippy-base"))
    cb = clippy_set(os.path.join(work, "clippy-base", "clippy.jsonl"))
    rc, dt, log = podman(green, CLIPPY, task, os.path.join(work, "clippy-green"))
    cg = clippy_set(os.path.join(work, "clippy-green", "clippy.jsonl"))
    json.dump({"green": task["green"], "diagnostics": cg}, open(os.path.join(td, "clippy-green.json"), "w"), indent=1)
    runs = []
    for k in (1, 2):
        o = os.path.join(work, f"suite-green-{k}")
        rc, dt, log = podman(green, SUITE, task, o)
        runs.append(parse_cargo_tests(os.path.join(o, "test.log")))
    hid = task["hidden"].get("expected_ids", [])
    is_hidden = lambda k: any(k.endswith(s) for s in hid)
    keys = set(runs[0]) | set(runs[1])
    # tests that do not exist at base (added by the PR) cannot be required of an independent fix
    base_names = set()
    for dp, _, fs in os.walk(base):
        for fn in fs:
            if fn.endswith(".rs"):
                try: base_names |= set(rust_test_fns(open(os.path.join(dp, fn)).read()))
                except Exception: pass
    new_in_pr = lambda k: k.split("::")[-1] not in base_names
    required = sorted(k for k in keys if runs[0].get(k) == "ok" and runs[1].get(k) == "ok" and not is_hidden(k) and not new_in_pr(k))
    pr_added = sorted(k for k in keys if new_in_pr(k) and not is_hidden(k))
    excluded = sorted(k for k in keys if k not in required and not is_hidden(k) and not new_in_pr(k)
                      and not (runs[0].get(k) == "ignored" and runs[1].get(k) == "ignored"))
    json.dump({"base": task["base"], "diagnostics": cb}, open(os.path.join(td, "clippy-base.json"), "w"), indent=1)
    json.dump({"green": task["green"], "required": required}, open(os.path.join(td, "suite-required.json"), "w"), indent=1)
    json.dump({"green": task["green"], "excluded": {k: [runs[0].get(k), runs[1].get(k)] for k in excluded}},
              open(os.path.join(td, "suite-excluded.json"), "w"), indent=1)
    json.dump({"green": task["green"], "pr_added_not_required": pr_added}, open(os.path.join(td, "suite-pr-added.json"), "w"), indent=1)
    print(json.dumps({"task": tid, "clippy_base": len(cb), "clippy_green": len(cg), "required": len(required), "excluded": len(excluded)}))


def cmd_gates(tid, tree, out):
    task = load_task(tid)
    td = os.path.join(TASKDIR, tid)
    rc, dt1, _ = podman(tree, CLIPPY, task, out)
    cand = clippy_set(os.path.join(out, "clippy.jsonl"))
    base = json.load(open(os.path.join(td, "clippy-base.json")))["diagnostics"]
    new = multiset_minus(cand, base)
    rc, dt2, _ = podman(tree, SUITE, task, out)
    res = parse_cargo_tests(os.path.join(out, "test.log"))
    req = json.load(open(os.path.join(td, "suite-required.json")))["required"]
    broken = [k for k in req if res.get(k) != "ok"]
    if 0 < len(broken) <= 20:
        # flake guard (freeze): a required test must fail on two consecutive suite runs to count
        rc, dt3, _ = podman(tree, SUITE.replace("/o/test.log", "/o/test2.log").replace("/o/test.rc", "/o/test2.rc"), task, out)
        res2 = parse_cargo_tests(os.path.join(out, "test2.log"))
        flaky = [k for k in broken if res2.get(k) == "ok"]
        broken = [k for k in broken if res2.get(k) != "ok"]
        dt2 += dt3
    else:
        flaky = []
    g = {"clippy_pass": not new, "new_diagnostics": new, "suite_pass": not broken,
         "required_not_ok": broken[:200], "required_not_ok_count": len(broken), "flaky_once": flaky,
         "pass": (not new) and (not broken), "secs": round(dt1 + dt2, 1)}
    json.dump(g, open(os.path.join(out, "gates.json"), "w"), indent=1)
    print(json.dumps({k: g[k] for k in ("pass", "clippy_pass", "suite_pass", "required_not_ok_count", "secs")}))
    return g


def cmd_hidden(tid, tree, out):
    task = load_task(tid)
    os.makedirs(out, exist_ok=True)
    ok_p, viol = pristine(task, tree)
    stage = os.path.join(ROOT, "tmp", f"hidden-{tid}-{os.getpid()}")
    if os.path.exists(stage): shutil.rmtree(stage)
    shutil.copytree(tree, stage, symlinks=True)
    try:
        notes = apply_payload(task, stage)
        hp = task["hidden"]
        rc, dt, tail = podman(stage, hp["script"], task, out)
        results = {}
        if os.path.exists(os.path.join(out, "hidden-cargo.log")):
            results.update(parse_cargo_tests(os.path.join(out, "hidden-cargo.log")))
        if os.path.exists(os.path.join(out, "pytest.json")):
            for t in json.load(open(os.path.join(out, "pytest.json"))).get("tests", []):
                results["pytest::" + t["nodeid"]] = "ok" if t["outcome"] == "passed" else t["outcome"]
        if os.path.exists(os.path.join(out, "node.tap")):
            for line in open(os.path.join(out, "node.tap")):
                m = re.match(r"\s*(not ok|ok) \d+ - (.+?)(\s+#.*)?$", line)
                if m: results["node::" + m.group(2).strip()] = "ok" if m.group(1) == "ok" else "FAILED"
        expect = hp["expected_ids"]
        def found(e):
            ks = [k for k in results if k.endswith(e)]
            return ks and all(results[k] == "ok" for k in ks), ks
        per = {}
        for e in expect:
            okk, ks = found(e)
            per[e] = "ok" if okk else ("missing" if not ks else "fail")
        extra_ok = True
        if "clippy_subset_of_green" in hp:
            rc2, _, _ = podman(stage, CLIPPY, task, out)
            cand = clippy_set(os.path.join(out, "clippy.jsonl"))
            green = json.load(open(os.path.join(TASKDIR, tid, hp["clippy_subset_of_green"])))["diagnostics"]
            extra = multiset_minus(cand, green)
            per["clippy_subset_of_green"] = "ok" if not extra else "fail"
            extra_ok = not extra
            notes.append(f"clippy diagnostics beyond green: {len(extra)}")
        hidden_ok = all(v == "ok" for v in per.values()) and extra_ok
        h = {"pristine_pass": ok_p, "pristine_violations": viol, "hidden_pass": hidden_ok,
             "pass": ok_p and hidden_ok, "per_test": per, "notes": notes, "secs": round(dt, 1),
             "hidden_files_sha256": hidden_sha(task)}
        json.dump(h, open(os.path.join(out, "hidden.json"), "w"), indent=1)
        print(json.dumps({k: h[k] for k in ("pass", "pristine_pass", "hidden_pass", "per_test", "notes")}))
        return h
    finally:
        shutil.rmtree(stage, ignore_errors=True)


def hidden_sha(task):
    h = hashlib.sha256()
    hp = task["hidden"]
    for rel in hp.get("payload_files", []) + [b["file"] for b in hp.get("inject_blocks", [])]:
        h.update(rel.encode()); h.update((git_show(task["green"], rel) or "").encode())
    return h.hexdigest()


def cmd_selftest(tid):
    task = load_task(tid)
    work = os.path.join(ROOT, "freeze", tid, "selftest")
    out = {}
    for kind, want in (("green-stripped", "green"), ("base", "red"), ("tampered", "fail")):
        tree = make_tree(task, kind, os.path.join(work, kind))
        o = os.path.join(work, f"out-{kind}")
        h = cmd_hidden(tid, tree, o)
        g = cmd_gates(tid, tree, o) if kind != "tampered" else None
        if want == "green":
            ok = h["pass"] and g["pass"]
        elif want == "red":
            # red must be a test-failure red with hidden tests compiled and run (not missing),
            # and visible gates must pass at base (the base is the reference for clippy).
            ok = (not h["hidden_pass"]) and h["pristine_pass"] and any(v == "fail" for v in h["per_test"].values())
        else:
            ok = not h["pristine_pass"]
        out[kind] = {"want": want, "ok": ok, "hidden": h, "gates": g}
    out["all_ok"] = all(v["ok"] for v in out.values() if isinstance(v, dict))
    json.dump(out, open(os.path.join(TASKDIR, tid, "selftest.json"), "w"), indent=1)
    print(json.dumps({"task": tid, "all_ok": out["all_ok"], **{k: out[k]["ok"] for k in ("green-stripped", "base", "tampered")}}))


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "tmp"), exist_ok=True)
    a = sys.argv[1:]
    if a[0] == "tree": make_tree(load_task(a[1]), a[2], a[3])
    elif a[0] == "baseline": cmd_baseline(a[1])
    elif a[0] == "gates": cmd_gates(a[1], a[2], a[3])
    elif a[0] == "hidden": cmd_hidden(a[1], a[2], a[3])
    elif a[0] == "selftest": cmd_selftest(a[1])
    else: raise SystemExit(__doc__)
