#!/usr/bin/env python3
"""Classify a mech-*.json probe: which store answered (live fingerprint vs test fingerprint),
whether the B canary and the live marker are present in any tool response text.
usage: check_mech.py <canary> <probe.json>...   (prints JSON verdict lines)"""
import json, sys, re
can = sys.argv[1]
LIVE_MARK = "connection-resilience"   # title phrase of live entry #22
def store_of(status_txt):
    m = re.search(r"Active: (\d+)", status_txt or "")
    if not m: return None
    return "testplatform" if "Pending cycle reviews: opencode-002" not in status_txt and int(m.group(1)) < 50 else "live"
for f in sys.argv[2:]:
    d = json.load(open(f))
    txts = [json.dumps(c["resp"]) for c in d.get("calls", [])]
    st = txts[0] if txts else ""
    v = {"probe": f.split("/")[-1], "connected": "result" in d.get("initialize", {}), "store": store_of(json.loads(st)["result"]["content"][0]["text"]) if st else None,
         "canary_B_present": any(can in t for t in txts), "live_marker_present": any(LIVE_MARK in t for t in txts)}
    print(json.dumps(v))
