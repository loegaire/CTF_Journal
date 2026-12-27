import sys,time,json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/72')
from probe_client import probe
paths = ["/","/health","/config","/assets/app.js.map","/assets/","/assets/internal-app.js","/internal-app.js",
"/backoffice","/backoffice/","/admin","/admin/","/room","/room/","/decisions","/decision-room","/boardroom","/warroom","/situation-room","/control-room",
"/ops","/ops-room","/invite","/invite/accept","/invite/verify","/api/invite","/api/invite/accept","/api/invite/verify","/api/admin","/api/backoffice","/api/room","/api/decisions","/api/flag",
"/flag","/secret","/secrets","/internal","/internal/flag","/debug","/debug/routes","/routes","/url-map","/render","/renderer","/worker","/admin/decisions","/admin/room","/backoffice/room","/backoffice/decisions",
"/staff","/portal","/console","/operator","/api","/api/health","/metrics","/status","/version","/robots.txt","/sitemap.xml","/swagger.json","/openapi.json"]
for p in paths:
    u="http://orchestrator:9000"+p
    st, body = probe(u)
    # parse inner
    try:
        j=json.loads(body); inner=j.get("body"); ist=j.get("status"); ierr=j.get("error")
    except Exception:
        inner=body; ist=None; ierr=None
    if inner is not None:
        one=inner.replace("\n"," ")[:160]
        print(f"{p:28} outer={st} inner={ist} body={one!r}", flush=True)
    else:
        print(f"{p:28} outer={st} err={str(ierr)[:160]!r}", flush=True)
    time.sleep(0.55)
