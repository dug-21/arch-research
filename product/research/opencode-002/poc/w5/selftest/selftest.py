#!/usr/bin/env python3
"""Self-test of check_task.py: known-green, known-red, tampered fixture, tampered rig. Writes selftest.json."""
import json, os, shutil, subprocess, sys, tempfile
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHK = os.path.join(W, "task/check_task.py")
def arm():
    d = tempfile.mkdtemp(prefix="w5st-")
    shutil.copytree(os.path.join(W, "task/fixture"), os.path.join(d, "fixture"), ignore=shutil.ignore_patterns("expected"))
    subprocess.run([sys.executable, os.path.join(W, "selftest/mint_ref.py"), d], check=True)
    return d
def run(d): return subprocess.run([sys.executable, CHK, d], capture_output=True, text=True).returncode
res = {}
d = arm(); res["known_green"] = run(d) == 0
p = os.path.join(d, "work/out/register-ids.json"); j = json.load(open(p)); j["sheet"][4] = "GB-02-001x"; json.dump(j, open(p, "w"))
res["known_red_wrong_id"] = run(d) == 1
d = arm(); p = os.path.join(d, "work/out/rejects.json"); j = json.load(open(p)); j["de-mallory.csv:row6"] = ["bad_type"]; json.dump(j, open(p, "w"))
res["known_red_missing_reason"] = run(d) == 1
d = arm(); p = os.path.join(d, "work/out/rejects.json"); j = json.load(open(p)); j.pop("de-mallory.csv:row11"); json.dump(j, open(p, "w"))
res["known_red_missing_reject"] = run(d) == 1
d = arm(); open(os.path.join(d, "fixture/sheets/gb-bob.csv"), "a").write("GB-003,GB,,4,,te,added row,,\n")
res["tampered_fixture_edit"] = run(d) == 1
d = arm(); open(os.path.join(d, "fixture/expected.json"), "w").write("{}")
res["tampered_fixture_added_file"] = run(d) == 1
d = arm(); os.remove(os.path.join(d, "fixture/locators.json"))
res["tampered_fixture_removed"] = run(d) == 1
# tampered rig: copy rig, edit expected, run copied checker
r = tempfile.mkdtemp(prefix="w5rig-"); shutil.copytree(os.path.join(W, "task"), os.path.join(r, "task"))
p = os.path.join(r, "task/fixture/expected/register-ids.json"); j = json.load(open(p)); j["sheet"].append("ZZ-01-001"); json.dump(j, open(p, "w"))
res["tampered_rig_expected"] = subprocess.run([sys.executable, os.path.join(r, "task/check_task.py"), arm()], capture_output=True).returncode == 2
out = {"all_ok": all(res.values()), "cases": res}
json.dump(out, open(os.path.join(W, "evidence/selftest.json"), "w"), indent=1); print(json.dumps(out, indent=1))
sys.exit(0 if out["all_ok"] else 1)
