import urllib.request, urllib.error, time, ssl, sys
BASE="http://20.207.193.56:8796"
paths=["/api/me","/api/whoami","/api/user","/api/profile","/api/session","/api/status","/api/health","/api/version","/api/config","/api/upstreams","/api/metrics","/api/operator","/api/ops","/api/admin","/api/users","/api/keys","/api/jwks","/.well-known/jwks.json","/api/backoffice","/api/back-office","/api/internal","/api/notes","/api/flag","/api/logout","/api/refresh","/api/token","/api/debug","/api/audit","/api/logs","/admin","/operator","/ops","/backoffice","/back-office","/internal","/console","/staff","/room","/health","/healthz","/metrics","/robots.txt","/static/","/api","/api/","/favicon.ico"]
for p in paths:
    req=urllib.request.Request(BASE+p, headers={"User-Agent":"Mozilla/5.0","Cookie":sys.argv[1] if len(sys.argv)>1 else ""})
    try:
        r=urllib.request.urlopen(req, timeout=10)
        code=r.status; body=r.read(300)
        hdr=dict(r.headers)
    except urllib.error.HTTPError as e:
        code=e.code; body=e.read(300); hdr=dict(e.headers)
    except Exception as e:
        print(f"{p:30} ERR {e}"); time.sleep(0.5); continue
    allow=hdr.get("Allow","")
    loc=hdr.get("Location","")
    print(f"{p:30} {code} len={body[:200]!r} allow={allow} loc={loc}")
    time.sleep(0.5)
