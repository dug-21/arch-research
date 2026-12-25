#!/usr/bin/env python3
"""Amendment 5: re-apply the corrected secrecy check to a finished run's kept logs (outcome-independent)."""
import glob, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rig"))
import check, drive  # noqa
ev = sys.argv[1]
s = json.load(open(os.path.join(ev, "summary.json")))
task = check.load_task(s["task"])
hits = drive.secrecy(task, sorted(glob.glob(os.path.join(ev, "a*-agent.jsonl"))))
old = list(s["invalid"])
s["invalid"] = [x for x in s["invalid"] if x != "secrecy"] + (["secrecy"] if hits else [])
s["secrecy_hits"] = hits
s["amendment5_rescan"] = {"invalid_before": old, "invalid_after": s["invalid"], "hits_after": hits}
json.dump(s, open(os.path.join(ev, "summary.json"), "w"), indent=1)
print(json.dumps(s["amendment5_rescan"]))
