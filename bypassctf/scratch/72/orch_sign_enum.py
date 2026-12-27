import sys,time,json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/72')
from probe_client import probe
paths=["/sign","/verify","/validate","/introspect","/mint","/issue","/encode","/decode","/keys","/jwks","/.well-known/jwks.json","/public-key","/pubkey","/token","/tokens","/jwt","/jwt/sign","/jwt/verify","/api/sign","/api/verify","/api/validate","/api/introspect","/api/mint","/api/issue","/api/token","/api/keys","/api/jwks","/invite/sign","/invite/mint","/invite/validate","/invite/verify","/invite/create","/invite/issue","/invite/new","/invites/create","/invites/sign","/invitations","/invitation","/render/invite","/invite/render","/render-token","/sign-invite","/mint-invite","/create-invite","/api/invite/sign","/api/invite/mint","/api/invite/validate","/api/invite/verify","/api/invite/create","/api/invite/issue","/api/invite/new","/api/invites/create","/api/invites/sign","/api/invitations","/api/v1/invite","/api/v1/verify","/api/v1/sign","/healthz","/ready","/readyz","/live","/livez","/info","/manage","/management"]
for p in paths:
    st,b=probe("http://orchestrator:9000"+p)
    try:
        j=json.loads(b); inner=j.get("status"); body=(j.get("body") or "")[:120].replace("\n"," "); err=j.get("error","")[:80]
    except Exception:
        inner=None; body=b[:120]; err=""
    if not (inner==404 and "Not Found" in body):
        print(f"HIT? {p:28} outer={st} inner={inner} {body!r} {err!r}", flush=True)
    time.sleep(0.4)
print("DONE", len(paths))
