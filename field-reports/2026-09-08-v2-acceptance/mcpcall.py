#!/usr/bin/env python3
"""Direct stdio JSON-RPC client for mcp/server.py — one process, N tools/call, JSON out.

Usage: mcpcall.py '<tool>' '<json args>' ['<tool2>' '<json args2>' ...]
Env passes through; RECRUITING_* and SIFT_RECRUITING_CONTACT set by the caller's shell.
"""
import json, os, subprocess, sys, threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ["REPO"]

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
