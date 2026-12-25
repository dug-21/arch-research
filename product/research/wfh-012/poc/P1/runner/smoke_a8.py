import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rig"))
import drive
out = sys.argv[1]
cwd = "/tmp/wfh-012-repro/smoke-cwd"; os.makedirs(cwd, exist_ok=True)
env = drive.agent_env({"id": "smoke"}, "smoke-a8")
b = drive.unimatrix_snapshot()
r = drive.claude(cwd, "Reply with the single word OK. Then run the shell command `echo HOME=$HOME`.", "Bash", f"{out}/stream.jsonl", env)
a = drive.unimatrix_snapshot()
json.dump({"session": {k: v for k, v in r.items()}, "env_HOME": env["HOME"], "env_CLAUDE_CONFIG_DIR": env["CLAUDE_CONFIG_DIR"],
           "snapshot_before": b, "snapshot_after": a, "diff": drive.snapshot_diff(b, a)}, open(f"{out}/smoke.json", "w"), indent=1, default=str)
