#!/usr/bin/env python3
"""Self-check: the router echo and the stop check stay silent on helper reports. Run: python3 -I -B test_quiet_on_helpers.py"""
import json, os, subprocess, sys, tempfile

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "llllloc_hooks.py")
HUMAN = {"type": "user", "origin": {"kind": "human"}, "message": {"content": "update my workflow"}}
ROUTER = {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": "llllloc:router"}}]}}
LAUNCH = {"type": "user", "message": {"content": [{"type": "tool_result", "content": "Async agent launched successfully."}]}}
PEER = {"type": "user", "isMeta": True, "origin": {"kind": "peer"}, "message": {"content": "report"}}


def text(t):
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": t}]}}


def run(mode, lines=(), **payload):
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl") as f:
        f.write("\n".join(json.dumps(x) for x in lines))
        f.flush()
        if lines:
            payload["transcript_path"] = f.name
        r = subprocess.run([sys.executable, "-I", "-B", HOOK, mode], input=json.dumps(payload), capture_output=True, text=True)
    assert not r.stderr, r.stderr
    return r.stdout


# router echo: his words get the reminder, a helper report or a notice gets nothing
assert "core rule 9" in run("router-echo", prompt="do all except: 9,7")
assert "arrived at" in run("router-echo", prompt="")
assert run("router-echo", prompt='Another Claude session sent a message:\n<agent-message from="a1">\n[Subagent hand-back] ...') == ""
assert run("router-echo", prompt="[SYSTEM NOTIFICATION - NOT USER INPUT]\n<task-notification>") == ""
# stop check: a status note while a helper is out passes, the reply after every helper is back needs the lines
assert run("stop-check", [HUMAN, ROUTER, LAUNCH, text("waiting for the helper")]) == ""
assert "Loaded" in run("stop-check", [HUMAN, ROUTER, LAUNCH, PEER, text("the report")])
assert run("stop-check", [HUMAN, ROUTER, LAUNCH, LAUNCH, PEER, text("one helper is back")]) == ""
assert "Loaded" in run("stop-check", [HUMAN, ROUTER, text("a reply with no lines")])
assert run("stop-check", [HUMAN, ROUTER, LAUNCH, PEER, text("done\n\n**Loaded:** `core`\n\n**Time:** `1 min 2 s`")]) == ""
print("quiet-on-helpers: 9 checks pass")
