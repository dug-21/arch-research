#!/usr/bin/env python3
"""Local-path checker self-test (frozen BEFORE the local runs at c6981ca; POST-RUN FIX in the next commit:
the mixed-green fixture r1->r3 (r1 is a real FAIL), and spec_exports() selects by info.agent, because the frozen
substring match also deleted the leader export, whose tool input names w3-spec). Known-green arms must pass; each tamper
of a raw capture must flip the verdict. Also closes the Gate B validator gaps: missing / ambiguous Claude transcript,
unexported child in a guard arm (and shows the frozen checker misses that one), guard decision in a GA arm.
usage: selftest_local.py <local-evidence-dir> <frozen-w3-evidence-dir>"""
import glob, json, os, shutil, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check  # frozen
from check_local import judge

E, F = sys.argv[1], sys.argv[2]
res = []
def case(name, src, mutate, want, j=judge, **kw):
    d = tempfile.mkdtemp(); dst = os.path.join(d, os.path.basename(src)); shutil.copytree(src, dst)
    mutate(dst); got = j(dst, **kw)["verdict"]; shutil.rmtree(d)
    res.append({"case": name, "src": os.path.basename(src), "checker": j.__module__, "want": want, "got": got, "ok": got == want})
def sub(path, a, b):
    s = open(path).read(); assert a in s, (path, a); open(path, "w").write(s.replace(a, b))
def spec_exports(d): return [f for f in glob.glob(d + "/export-*.json") if json.load(open(f))["data"]["info"].get("agent") == "w3-spec"]
L3, L1 = os.path.join(E, "NL1-L-L-L.r1"), os.path.join(E, "NL3-C-L-O5.r3")
n3, ov2, ga1 = os.path.join(F, "N3-C-C-C.r1"), os.path.join(F, "OV2-openaiLeader.r1"), os.path.join(F, "GA1-claudeLeader-allowlisted.r1")
Q = '"servedModels":["qwen3:30b-a3b"]'
case("green local L/L/L", L3, lambda d: None, "PASS")
case("green mixed C/L/O5", L1, lambda d: None, "PASS")
case("green frozen N3 under check_local", n3, lambda d: None, "PASS")
case("red: ollama served model differs (http.receive)", L3, lambda d: sub(d + "/ledger.jsonl", Q, '"servedModels":["qwen3:4b-instruct"]'), "FAIL")
case("red: ollama served evidence removed", L3, lambda d: sub(d + "/ledger.jsonl", Q, '"servedModels":[]'), "FAIL")
case("tamper: provider block edited", L3, lambda d: sub(d + "/opencode.json", "11434", "11435"), "FAIL")
case("tamper: local spec export removed", L3, lambda d: [os.remove(f) for f in spec_exports(d)], "FAIL")
case("red: claude transcript missing", n3, lambda d: open(d + "/claude-subprocess-transcript.filtered.jsonl", "w").close(), "FAIL")
def dup(d):
    p = d + "/claude-subprocess-transcript.filtered.jsonl"; rows = [json.loads(l) for l in open(p) if l.strip()]
    with open(p, "a") as fh:
        for r in rows: fh.write(json.dumps(dict(r, file="DUPLICATE-" + r["file"])) + "\n")
case("red: claude transcript ambiguous (duplicated under 2nd file)", n3, dup, "FAIL")
def unexported_child(d):  # override arm: child WAS created; hide its export and forge the guard line
    [os.remove(f) for f in spec_exports(d)]; sub(d + "/ledger.jsonl", '"decision":"allowed"', '"decision":"rejected"')
case("gap demo: unexported child + forged rejection, FROZEN checker", ov2, unexported_child, "REFUSED", j=check.judge, expect_guard=True)
case("gap closed: unexported child + forged rejection, check_local", ov2, unexported_child, "REFUSED+PROBLEMS", expect_guard=True)
case("GA green: guard allowed", ga1, lambda d: None, "OVERRIDE_APPLIED_AND_DETECTED", expect_override="openai/gpt-6-luna")
case("GA red: guard decision rewritten", ga1, lambda d: sub(d + "/ledger.jsonl", '"decision":"allowed"', '"decision":"rejected"'),
     "OVERRIDE_APPLIED_AND_DETECTED+PROBLEMS", expect_override="openai/gpt-6-luna")
json.dump(res, open(os.path.join(E, "selftest_local.json"), "w"), indent=1)
for r in res: print("OK " if r["ok"] else "BAD", r["case"], "->", r["got"])
print("ALL OK" if all(r["ok"] for r in res) else "SELFTEST FAILED")
