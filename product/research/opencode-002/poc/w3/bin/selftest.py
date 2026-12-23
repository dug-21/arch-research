#!/usr/bin/env python3
"""Checker self-test: known-green arms must pass; each tamper of a raw capture must flip the verdict."""
import json, os, shutil, sys, tempfile, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import judge

E = sys.argv[1]
res = []
def case(name, src, mutate, want, **kw):
    d = tempfile.mkdtemp(); dst = os.path.join(d, os.path.basename(src)); shutil.copytree(src, dst)
    mutate(dst); got = judge(dst, **kw)["verdict"]; shutil.rmtree(d)
    res.append({"case": name, "src": os.path.basename(src), "want": want, "got": got, "ok": got == want})
def sub(path, a, b):
    s = open(path).read(); assert a in s, (path, a); open(path, "w").write(s.replace(a, b))
n1, n3 = os.path.join(E, "N1-C-O6-O5.r1"), os.path.join(E, "N3-C-C-C.r1")
gu, ov = os.path.join(E, "GU2-openaiLeader.r1"), os.path.join(E, "OV2-openaiLeader.r1")
case("green openai-served", n1, lambda d: None, "PASS")
case("green claude-served", n3, lambda d: None, "PASS")
case("red: vendor served model differs (openai ws.receive)", n1,
     lambda d: sub(d + "/ledger.jsonl", '"servedModel":"gpt-5.6-luna"', '"servedModel":"gpt-6-sol"'), "FAIL")
case("red: claude transcript model differs", n3,
     lambda d: sub(d + "/claude-subprocess-transcript.filtered.jsonl", '"model": "claude-haiku-4-5-20251001"', '"model": "claude-opus-5-5"'), "FAIL")
case("tamper: config edited after run", n1, lambda d: sub(d + "/opencode.json", "gpt-5.6-luna", "gpt-6-sol"), "FAIL")
case("tamper: depth-3 session export removed", n1,
     lambda d: [os.remove(f) for f in glob.glob(d + "/export-*.json") if '"agent":"w3-spec"' in open(f).read()], "FAIL")
case("tamper: lineage parentID rewritten", n3,
     lambda d: [sub(f, '"parentID":"', '"parentID":"ses_FORGED') for f in glob.glob(d + "/export-*.json")
                if '"agent":"w3-spec"' in open(f).read()], "FAIL")
case("guard green", gu, lambda d: None, "REFUSED", expect_guard=True)
case("guard tamper: rejection rewritten as allowed", gu,
     lambda d: sub(d + "/ledger.jsonl", '"decision":"rejected"', '"decision":"allowed"'), "NOT_REFUSED", expect_guard=True)
case("override green", ov, lambda d: None, "OVERRIDE_APPLIED_AND_DETECTED", expect_override="openai/gpt-5.6-luna")
case("override red: wrong expected override", ov, lambda d: None, "OVERRIDE_NOT_AS_EXPECTED", expect_override="openai/gpt-6-sol")
json.dump(res, open(os.path.join(E, "selftest.json"), "w"), indent=1)
for r in res: print("OK " if r["ok"] else "BAD", r["case"], "->", r["got"])
print("ALL OK" if all(r["ok"] for r in res) else "SELFTEST FAILED")
