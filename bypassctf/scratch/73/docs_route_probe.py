#!/usr/bin/env python3
"""GET probe of docs/openapi and alternate-namespace root paths (405 = route exists)."""
import sys, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

PATHS = [
 "/openapi.json", "/api/openapi.json", "/swagger.json", "/api/swagger.json", "/swagger.yaml",
 "/api-docs", "/api-docs/", "/docs", "/docs/", "/api/docs", "/api/docs/", "/redoc", "/api/redoc",
 "/api/schema", "/api/schema.json", "/api/routes", "/api/endpoints", "/api/help", "/help", "/api/",
 "/api/v1", "/api/v1/", "/api/v2", "/api/v2/", "/api/v3",
 "/api/admin", "/api/admin/", "/api/operator", "/api/operator/", "/api/ops", "/api/ops/",
 "/api/internal", "/api/internal/", "/api/box", "/api/box/", "/api/files", "/api/files/",
 "/api/flag", "/api/flag/", "/api/incident", "/api/incident/", "/api/review", "/api/review/",
 "/api/archive", "/api/archive/", "/api/health", "/api/healthz", "/api/status", "/api/version",
 "/api/config", "/api/env", "/api/whoami", "/api/me", "/api/console", "/api/panel",
 "/health", "/healthz", "/api/metrics", "/metrics", "/api/rules", "/api/data",
 "/api/token", "/api/token/", "/api/transport", "/api/transport/", "/api/session/", "/api/gateway/",
]

def main():
    hits = 0
    for i, p in enumerate(PATHS):
        try:
            st, hd, b = gw.http_get(p, timeout=15)
        except Exception as e:
            print("ERR", p, str(e)[:60], flush=True); time.sleep(2); continue
        if st != 404 or b.strip() != b'{"error":"not found"}':
            hits += 1
            print("HIT", st, p, "Allow:", hd.get("Allow", ""), "len", len(b), b[:140], flush=True)
        time.sleep(0.5)
    print("done", len(PATHS), "hits", hits, flush=True)

if __name__ == '__main__':
    main()
