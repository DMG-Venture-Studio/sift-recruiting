#!/usr/bin/env python3
"""Direct stdio JSON-RPC client for mcp/server.py — one process, N tools/call, JSON out.

Committed as EVIDENCE, not as a tool: it is how the served calls in this run record were made, kept
so a reader can re-run one rather than trust a pasted payload. It pins a protocol version and lives
in a tree `tools/relock.py` does not hash, so it records 2026-09-08 and will not follow the server.
The second run that needs it is the one that moves it to `tools/`.

Usage: REPO=<repo root> mcpcall.py '<tool>' '<json args>' ['<tool2>' '<json args2>' ...]
Env passes through; the caller's shell sets RECRUITING_* and SIFT_RECRUITING_CONTACT.
"""
import json, os, subprocess, sys, threading

REPO = os.environ.get("REPO")
if not REPO:
    raise SystemExit("mcpcall: set $REPO to this repository's root — it is where mcp/server.py is run from")

proc = subprocess.Popen(
    ["uv", "run", "--script", os.path.join(REPO, "mcp", "server.py")],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    text=True, bufsize=1, cwd=REPO,
)
errs = []
threading.Thread(target=lambda: errs.extend(proc.stderr.readlines()), daemon=True).start()

def send(obj):
    proc.stdin.write(json.dumps(obj) + "\n")
    proc.stdin.flush()

def read():
    while True:
        line = proc.stdout.readline()
        if not line:
            raise SystemExit("server closed stdout; stderr:\n" + "".join(errs))
        line = line.strip()
        if not line:
            continue
        try:
            return json.loads(line)
        except ValueError:
            continue

send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
      "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                 "clientInfo": {"name": "acceptance-run-27", "version": "1"}}})
init = read()
send({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})

out = {"server": init.get("result", {}).get("serverInfo"), "calls": []}
args = sys.argv[1:]
i, rid = 0, 2
while i < len(args):
    tool, payload = args[i], json.loads(args[i + 1])
    send({"jsonrpc": "2.0", "id": rid, "method": "tools/call",
          "params": {"name": tool, "arguments": payload}})
    resp = read()
    res = resp.get("result", {})
    value = res.get("structuredContent")
    if value is None:
        content = res.get("content") or []
        value = content[0].get("text") if content else resp
    out["calls"].append({"tool": tool, "arguments": payload, "result": value})
    i, rid = i + 2, rid + 1

proc.stdin.close()
proc.wait(timeout=30)
out["stderr"] = "".join(errs).strip().splitlines()
print(json.dumps(out, indent=2, ensure_ascii=False))
