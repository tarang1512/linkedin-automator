#!/usr/bin/env python3
"""Set a file on a page's <input type=file> via CDP (bypasses broken upload tool)."""
import json
import sys
import urllib.request
import websocket

FILE = sys.argv[1] if len(sys.argv) > 1 else "/tmp/openclaw/uploads/gemini-tiny.jpg"
URL_MATCH = sys.argv[2] if len(sys.argv) > 2 else "linkedin.com/sharing/compose"

def main():
    targets = json.load(urllib.request.urlopen("http://127.0.0.1:9222/json"))
    page = None
    for t in targets:
        if t.get("type") == "page" and URL_MATCH in (t.get("url") or ""):
            page = t
            break
    if not page:
        print("ERROR: no target matching", URL_MATCH)
        for t in targets:
            print("  ", t.get("type"), t.get("url"))
        return 1

    ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=20)
    mid = 0
    def call(method, **params):
        nonlocal mid
        mid += 1
        ws.send(json.dumps({"id": mid, "method": method, "params": params}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get("id") == mid:
                return msg

    call("DOM.enable")
    doc = call("DOM.getDocument", depth=-1, pierce=True)
    root = doc["result"]["root"]["nodeId"]

    q = call("DOM.querySelectorAll", nodeId=root, selector='input[type="file"]')
    node_ids = q["result"]["nodeIds"]
    print("file inputs found:", len(node_ids))
    if not node_ids:
        print("ERROR: no file input")
        return 2

    ok = False
    for nid in node_ids:
        r = call("DOM.setFileInputFiles", files=[FILE], nodeId=nid)
        if "error" in r:
            print("  node", nid, "error:", r["error"].get("message"))
        else:
            print("  node", nid, "OK")
            ok = True
    ws.close()
    print("RESULT:", "SET" if ok else "FAILED")
    return 0 if ok else 3

raise SystemExit(main())
