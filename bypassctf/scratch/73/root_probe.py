#!/usr/bin/env python3
"""Root-level review/incident/archive/ops/access page probe (slow)."""
import sys, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

PATHS = ["/review", "/review/", "/incident", "/incidents", "/incident-review", "/incident_review",
         "/incidents/review", "/review/incident", "/reviews", "/postmortem", "/timeline",
         "/ops", "/ops/", "/oncall", "/noc", "/sre", "/netops", "/secops", "/dbre",
         "/ga", "/oa", "/access", "/access/", "/operator/access", "/operator-access",
         "/operator_access", "/operator/token", "/telemetry-archive", "/telemetry_archive",
         "/telemetry/archive", "/archive/telemetry", "/archive.json", "/telemetry-archive.json",
         "/rules", "/rules.json", "/telemetry-rules.json",
         "/assets/", "/assets/console.js", "/assets/admin.js", "/assets/operator.js",
         "/assets/review.js", "/assets/review.min.js", "/assets/operator.min.js", "/assets/gw.js",
         "/assets/gateway.js", "/assets/worker.js", "/static/", "/assets2/",
         "/v2/", "/gw/", "/gw/v2", "/v2/gateway", "/v2/session", "/v2/token/exchange",
         "/.well-known/openid-configuration", "/.well-known/jwks.json",
         "/.well-known/oauth-authorization-server", "/jwks.json", "/api/jwks",
         "/api/.well-known/jwks.json", "/api/token/jwks", "/api/token/.well-known",
         "/api/v2/session", "/api/v2/token/exchange", "/api/v1/session"]

def main():
    hits = 0
    for p in PATHS:
        try:
            st, hd, b = gw.http_get(p, timeout=12)
        except Exception as e:
            print("ERR", p, str(e)[:60], flush=True); time.sleep(3); continue
        if st != 404 or b.strip() != b'{"error":"not found"}':
            hits += 1
            print("HIT", st, p, "Allow:", hd.get("Allow", ""), "len", len(b), b[:160], flush=True)
        time.sleep(0.8)
    print("done hits", hits, flush=True)

if __name__ == '__main__':
    main()
