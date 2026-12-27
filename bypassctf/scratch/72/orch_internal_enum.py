import sys,time,json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/72')
from probe_client import probe
paths=["/internal/invite","/internal/invite/accept","/internal/invite/verify","/internal/invite/validate","/internal/verify","/internal/validate","/internal/sign","/internal/backoffice","/internal/room","/internal/decisions","/internal/admin","/internal/health","/internal/config","/internal/render","/internal/flag","/internal/api","/internal/api/flag",
"/_invite","/_internal","/__internal","/_admin","/__admin","/_backoffice","/__backoffice","/_room","/__room","/_decisions","/__decisions",
"/internal-api","/internal_api","/internal-api/invite","/internal-api/invite/accept","/api/internal/invite","/api/internal/invite/accept","/api/internal/room","/api/internal/decisions","/api/internal/flag",
"/invite-service","/invite-service/accept","/invite-service/verify","/renderer/invite","/renderer/room","/renderer/decisions","/renderer/flag","/renderer/config","/renderer/health","/worker/invite","/worker/room","/worker/decisions","/worker/flag",
"/v1/invite","/v1/room","/v1/decisions","/v1/flag","/v1/backoffice","/backoffice/api/flag","/admin/api/flag","/ops/room","/ops/decisions","/ops/backoffice","/ops/flag",
"/decision","/decide","/decisions-room","/decision_room","/decisionroom","/decisionsroom","/room-of-decisions","/the-room","/theroom","/the_room","/war-room","/war_room","/board-room","/board_room","/situation-room","/sitroom","/control-room","/ops-room","/command-room","/operations-room","/incident-room","/meeting-room","/conference-room","/council-room","/executive-room","/briefing-room"]
seen=set()
for p in paths:
    if p in seen: continue
    seen.add(p)
    st,b=probe("http://orchestrator:9000"+p)
    try:
        j=json.loads(b); inner=j.get("status"); body=(j.get("body") or "")[:120].replace("\n"," "); err=j.get("error","")[:100]
    except Exception:
        inner=None; body=b[:120]; err=""
    if not (inner==404 and "Not Found" in body):
        print(f"HIT? {p:32} outer={st} inner={inner} {body!r} {err!r}", flush=True)
    time.sleep(0.35)
print("DONE", len(seen))
