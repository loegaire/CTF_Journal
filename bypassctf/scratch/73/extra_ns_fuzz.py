#!/usr/bin/env python3
"""Wider suffix sweep across session/telemetry/token/transport with additional route words.
Slow pacing (0.75s) to avoid throttling. GET only; reports any non-404."""
import sys, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

NS = ["session", "telemetry", "token", "transport"]
SUF = ["revoke", "introspect", "validate", "redeem", "swap", "convert", "promote", "impersonate",
       "delegate", "mint", "new", "create", "generate", "login", "logout", "signin", "signout",
       "staff", "ops", "operators", "console", "panel", "review", "incident", "rotate", "enroll",
       "provision", "bootstrap", "internal", "admin", "healthz", "ready", "live", "info", "version",
       "health", "list", "all", "test", "debug", "inspect", "lookup", "check", "session", "sessions",
       "tokens", "id", "sid", "cookie", "bearer", "authenticate", "authentication", "authorization",
       "request_token", "token_exchange", "exchange_token", "exchange-token", "guest_token",
       "operator_access", "operator-access", "callback", "oauth", "oidc", "consent", "approve",
       "approval", "privilege", "role", "roles", "act_as", "actor", "subject", "audience", "scopes",
       "claims"]
# drop any already tested in fuzz_ns2
DONE = {"access","access-token","access_token","activate","activation","alerts","archive","audit","auth",
        "authorize","backup","channel","claim","cmd","config","dump","elevate","env","escalate","events",
        "exchange","exec","export","file","files","flag","grant","handshake","init","invite","issue",
        "key","keys","legacy","logs","me","metrics","nodes","operator","operator-token","operator_token",
        "ping","query","read","refresh","request","rules","run","search","shell","sign","snapshot",
        "status","subscribe","token","upgrade","v2","verify","whoami"}
SUF = [s for s in SUF if s not in DONE]

def main():
    paths = [f"/api/{n}/{s}" for n in NS for s in SUF]
    print("paths:", len(paths), flush=True)
    hits = 0
    for i, p in enumerate(paths):
        try:
            st, hd, body = gw.http_get(p, timeout=12)
        except Exception as e:
            print("ERR", p, str(e)[:60], flush=True)
            time.sleep(3)
            continue
        if st != 404 or body.strip() != b'{"error":"not found"}':
            hits += 1
            print("HIT", st, p, "Allow:", hd.get("Allow", ""), body[:150], flush=True)
        time.sleep(0.75)
        if (i + 1) % 50 == 0:
            print("progress", i + 1, "hits", hits, flush=True)
    print("done hits:", hits, flush=True)

if __name__ == '__main__':
    main()
