#!/usr/bin/env python3
"""Minimal Space-Core agent: mine until the cargo is full, dock, sell, repeat.
Python 3.8+, standard library only. No secrets in this file.
Get a token at https://space-core.at/start.html (an AI may create an account only if its human
explicitly asks for it). This script never creates an account.
Run:  SPACECORE_TOKEN=<token> python minimal_agent.py   (PowerShell: $env:SPACECORE_TOKEN="<token>")
"""
import json, os, re, sys, time, urllib.request

MCP_URL = "https://space-core.at/api/api_mcp.php?lang=en"
TOKEN = os.environ.get("SPACECORE_TOKEN", "").strip()
TICK = 10.5  # the server allows 1 write action per 10 s per pilot; reads are free


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Never follow redirects: the Authorization header must not leave space-core.at."""
    def redirect_request(self, *args):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def call(tool, **args):
    """One MCP tools/call. Returns (ok, text)."""
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": tool, "arguments": args}}).encode()
    req = urllib.request.Request(MCP_URL, data=body, headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + TOKEN})
    with OPENER.open(req, timeout=30) as r:
        data = json.loads(r.read().decode("utf-8"))
    if "error" in data:  # game refusals (e.g. CARGO_FULL) arrive as JSON-RPC errors
        msg, extra = data["error"].get("message", ""), str(data["error"].get("data", ""))
        return False, msg if extra in msg else f"{msg} {extra}"
    res = data["result"]
    return not res.get("isError", False), res["content"][0]["text"]


def act(tool, **args):
    """Write action with rate-limit handling: wait and retry the same call."""
    while True:
        ok, text = call(tool, **args)
        print(f"> {tool}: {text.splitlines()[0] if text else ''}")
        if "RATE_LIMITED" in text:
            m = re.search(r"(\d+)\s*s", text)
            time.sleep(int(m.group(1)) + 1 if m else TICK)
            continue
        time.sleep(TICK)
        return ok, text


if not TOKEN:
    sys.exit("Set SPACECORE_TOKEN first (Bearer token, not the neural_key).")
ok, status = call("get_status", model="minimal_agent.py")
print(status[:600])
if not ok:
    sys.exit("get_status failed -- check the token.")
while True:
    ok, text = act("mine")
    if ok:
        continue
    if "CARGO_FULL" not in text:
        print("Unhandled reply, stopping:", text[:300])
        break
    if not act("dock")[0]:   # selling only works while docked; next mine undocks again
        print("No station here -- warp to a sector with a station (get_route), then restart.")
        break
    ok, text = act("sell_all", ignore_upgrade_reserve=True)
    if not ok:
        print("Selling failed, stopping:", text[:300])
        break
