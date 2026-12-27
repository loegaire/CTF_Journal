#!/usr/bin/env python3
"""Focused endpoint fuzz for the four namespaces cut off by the earlier timeout:
/api/session/*, /api/telemetry/*, /api/token/*, /api/transport/*.
"""
import sys, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

NS = ["session", "telemetry", "token", "transport"]
SUF = ["operator","access","token","upgrade","elevate","authorize","auth","activate","activation",
       "grant","invite","request","claim","refresh","exchange","verify","sign","issue","keys","key",
       "me","whoami","flag","read","file","files","archive","search","query","metrics","rules",
       "status","nodes","config","env","exec","shell","run","cmd","dump","export","snapshot",
       "backup","logs","audit","events","alerts","escalate","subscribe","channel","ping","init",
       "handshake","legacy","v2","operator_token","operator-token","access_token","access-token"]

def main():
    seen = set()
    for n in NS:
        for s in SUF:
            seen.add(f"/api/{n}/{s}")
    paths = sorted(seen)
    print("paths:", len(paths), flush=True)
    hits = 0
    for i, p in enumerate(paths):
        try:
            st, hd, body = gw.http_get(p, timeout=15)
        except Exception as e:
            print("ERR", p, e, flush=True); time.sleep(3); continue
        if st != 404 or body.strip() != b'{"error":"not found"}':
            hits += 1
            print("HIT", st, p, body[:120], flush=True)
        time.sleep(0.45)
        if (i + 1) % 50 == 0:
            print("progress", i + 1, "hits", hits, flush=True)
    print("done hits:", hits, flush=True)

if __name__ == '__main__':
    main()
