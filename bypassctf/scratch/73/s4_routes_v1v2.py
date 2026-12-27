#!/usr/bin/env python3
"""Versioned prefixed route oracle sweep: /api/v1|v2/<ns>/<suf> GET 405 detection."""
import sys, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

NS = ["admin", "operator", "operators", "ops", "internal", "debug", "box", "files", "flag", "archive",
      "gateway", "gw", "auth", "console", "panel", "review", "incident", "telemetry", "data", "metrics",
      "rules", "users", "me", "system", "staff", "oncall", "audit", "ingest", "export", "session",
      "transport", "token"]
SUF = ["", "index", "list", "read", "file", "files", "flag", "status", "token", "access", "exchange",
       "issue", "grant", "run", "exec", "shell", "debug", "operator", "box", "whoami", "query",
       "search", "verify", "handshake"]

def main():
    paths = []
    for v in ("v1", "v2"):
        for n in NS:
            for s in SUF:
                paths.append(f"/api/{v}/{n}" + (f"/{s}" if s else ""))
    print("paths", len(paths), flush=True)
    hits = 0; errs = 0
    for i, p in enumerate(paths):
        try:
            st, hd, b = gw.http_get(p, timeout=8)
        except Exception as e:
            errs += 1; print("ERR", p, str(e)[:40], flush=True); time.sleep(1.0); continue
        if not (st == 404 and b.strip() == b'{"error":"not found"}'):
            hits += 1; print("HIT", st, p, "Allow:", hd.get("Allow", ""), len(b), b[:120], flush=True)
        time.sleep(0.38)
        if (i + 1) % 200 == 0: print("progress", i + 1, "hits", hits, "errs", errs, flush=True)
    print("DONE hits", hits, "errs", errs, flush=True)

if __name__ == '__main__': main()
