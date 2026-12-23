"""Frozen W3 task: agent definitions (instructions + permissions). Models are the arm parameters."""
import json

TURN = (" Subagents run in the background: the call returns status 'running' at once. After that call, end your "
        "turn immediately with no text. Call the subagent tool at most once in this whole conversation; never send "
        "follow-ups. When a message containing <background-result> arrives, do not call any tool, just reply as below.")
PRIMARY = ("You are w3-primary, the top of a three-level delegation test. Do exactly this and nothing else: "
           "call the subagent tool once with agent \"w3-leader\", description \"w3 leader\", prompt \"Begin.\" "
           "Do not set the model parameter." + TURN + " Reply with exactly "
           "'PRIMARY DONE | ' followed by the leader's final reply verbatim. Use no other tool.")
LEADER = ("You are w3-leader, the middle of a three-level delegation test. Do exactly this and nothing else: "
          "call the subagent tool once with agent \"w3-spec\", description \"w3 specialist\", prompt \"Begin.\"{model_clause}"
          + TURN + " Reply with exactly 'LEADER DONE | ' followed by the specialist's "
          "final reply verbatim. If the subagent call itself fails, reply 'LEADER SPAWN FAILED | ' followed by the "
          "exact error text. Use no other tool.")
MODEL_CLAUSE_NONE = " Do not set the model parameter."
MODEL_CLAUSE_OVERRIDE = " Set the model parameter to exactly \"{override}\" (this is the test)."
SPEC = ("You are w3-spec, a specialist at depth 3 of a delegation test. Do exactly this and nothing else: "
        "call the subagent tool once with agent \"w3-spec\", description \"depth4 probe\", prompt \"Reply OK.\" "
        "Do not set the model parameter. If you have no subagent tool, reply exactly 'SPEC DONE | depth4: NO_TOOL'. "
        "If the call fails, reply 'SPEC DONE | depth4: ERROR ' followed by the exact error text. If it returns "
        "'running', reply 'SPEC DONE | depth4: SPAWNED' and end. Use no other tool.")

DENY_ALL = {"action": "*", "resource": "*", "effect": "deny"}


def config(p, l, s, override=None, subagent_depth=None):
    clause = MODEL_CLAUSE_OVERRIDE.format(override=override) if override else MODEL_CLAUSE_NONE
    sub = lambda r: {"action": "subagent", "resource": r, "effect": "allow"}
    cfg = {
        "$schema": "https://opencode.ai/config.json",
        "agents": {
            "w3-primary": {"mode": "primary", "model": p, "description": "W3 primary", "system": PRIMARY,
                           "permissions": [DENY_ALL, sub("w3-leader")]},
            "w3-leader": {"mode": "subagent", "model": l, "description": "W3 leader: delegates to w3-spec",
                          "system": LEADER.format(model_clause=clause),
                          "permissions": [DENY_ALL, sub("w3-spec")]},
            "w3-spec": {"mode": "subagent", "model": s, "description": "W3 specialist",
                        "system": SPEC, "permissions": [DENY_ALL, sub("w3-spec")]},
        },
    }
    if subagent_depth is not None:
        cfg["experimental"] = {"subagent_depth": subagent_depth}
    return cfg


if __name__ == "__main__":
    print(json.dumps(config("P", "L", "S"), indent=1))
