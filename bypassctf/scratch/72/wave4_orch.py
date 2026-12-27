import sys,time,json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/72')
from probe_client import probe, token
OP=token("operator")
paths=["/api/room/accept","/api/room/enter","/api/room/join","/api/decisions/accept","/api/decisions/enter","/api/decisions/join","/api/backoffice/accept","/api/backoffice/enter","/api/admin/accept","/api/admin/enter",
"/room/accept","/room/enter","/decisions/accept","/decisions/enter","/backoffice/accept","/backoffice/enter","/admin/accept","/admin/enter","/boardroom/accept","/boardroom/enter","/warroom/accept","/control-room/accept","/situation-room/accept","/command-center/accept","/decision-room/accept",
"/enter","/api/enter","/join","/api/join","/access","/api/access","/redeem","/api/redeem","/claim","/api/claim","/unlock","/api/unlock","/grant","/api/grant","/admit","/api/admit","/gate","/api/gate","/room-entry","/api/room-entry","/enter-room","/api/enter-room",
"/api/invite/room","/api/invite/decisions","/api/invite/enter","/invite/room","/invite/decisions","/invite/enter","/internal/room/accept","/internal/decisions/accept","/internal/invite/accept","/internal/accept","/internal/enter","/internal/join",
"/v1/room/accept","/v1/decisions/accept","/v1/room","/v1/decisions","/v1/backoffice","/v1/invite","/v1/flag","/backoffice/api/flag","/admin/api/flag","/ops/room","/ops/decisions","/ops/backoffice","/ops/flag",
"/decision","/decide","/decisions-room","/decision_room","/decisionroom","/decisionsroom","/room-of-decisions","/the-room","/theroom","/the_room","/war-room","/war_room","/board-room","/board_room","/situation-room","/sitroom","/control-room","/ops-room","/command-room","/operations-room","/incident-room","/meeting-room","/conference-room","/council-room","/executive-room","/briefing-room"]
seen=[]; [seen.append(p) for p in paths if p not in seen]
print("total",len(seen),flush=True)
for p in seen:
    st,b=probe("http://orchestrator:9000"+p, OP)
    try:
        j=json.loads(b); inner=j.get("status"); body=(j.get("body") or "")[:120].replace("\n"," "); err=j.get("error","")[:80]
    except Exception:
        inner=None; body=b[:120]; err=""
    if not (inner==404 and "Not Found" in body):
        print("HIT",p,"outer",st,"inner",inner,body,err,flush=True)
    time.sleep(0.45)
print("DONE")
