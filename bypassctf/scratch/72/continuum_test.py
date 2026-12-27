import sys,time,json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/72')
from probe_client import probe
ADMIN=open('/home/thinh/ctf/bypassctf/scratch/72/admin_token.txt').read().strip()
paths=["/","/dashboard","/backoffice","/room","/decisions","/admin","/api/probe","/api/invite/accept","/static/app.js","/room/decisions","/backoffice/room","/warroom","/boardroom","/situation-room","/control-room","/command-center","/hq","/ops-room","/staff-room","/api/admin/flag","/api/backoffice/flag"]
for p in paths:
    st,b=probe("http://continuum:3000"+p, ADMIN)
    try:
        j=json.loads(b); inner=j.get("status"); body=(j.get("body") or ""); err=j.get("error","")[:80]
    except Exception:
        inner=None; body=b; err=""
    print(f"{p:26} outer={st} inner={inner} len={len(body)} head={body[:80]!r} {err!r}", flush=True)
    if p=="/static/app.js":
        print("APPJS_MATCH", body.strip()==open('/home/thinh/ctf/bypassctf/scratch/72/app.js').read().strip())
    time.sleep(0.45)
print("DONE continuum")
