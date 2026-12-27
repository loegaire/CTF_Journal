import sys,time,urllib.request,urllib.error
B="http://20.207.193.56:8796"
TOK=open('/home/thinh/ctf/bypassctf/scratch/72/admin_token.txt').read().strip()
paths=[]
words=["backoffice","back-office","back_office","backOffice","room","rooms","decision","decisions","decision-room","decisions-room","decision_room","decisionroom","decisionsroom","boardroom","board-room","board_room","warroom","war-room","war_room","situation-room","situation_room","sitroom","sit-room","control-room","control_room","controlroom","ops-room","ops_room","opsroom","operations","operations-room","hq","headquarters","executive","exec","csuite","c-suite","directors","management","leadership","staff","staff-room","staffroom","admin","operator","operators","ops","internal","inside","inner","portal","console","control","mission-control","missioncontrol","command","command-center","commandcenter","noc","soc","flag","secret","secrets"]
prefixes=["/","/api/","/api/v1/","/admin/","/backoffice/","/ops/","/internal/","/staff/"]
for p in prefixes:
    for w in words:
        paths.append(p+w)
extra=["/backoffice/room","/backoffice/decisions","/backoffice/decision","/backoffice/board","/backoffice/flag","/backoffice/admin","/backoffice/home","/backoffice/index","/backoffice/dashboard","/backoffice/flag/room",
"/room/decisions","/room/flag","/rooms/decisions","/decisions/flag","/boardroom/decisions","/admin/room","/admin/decisions","/admin/boardroom","/admin/panel","/admin/console","/admin/dashboard","/admin/flag",
"/ops/decisions","/ops/room","/ops/flag","/ops-console","/internal/room","/internal/decisions","/internal/flag","/api/backoffice/room","/api/backoffice/decisions","/api/backoffice/flag","/api/room/decisions","/api/admin/room","/api/admin/decisions","/api/admin/flag","/api/staff/room","/api/ops/room","/api/internal/room",
"/api/invite","/api/invite/accept","/api/invite/create","/api/invite/mint","/api/invites","/api/invite/claim","/api/invite/verify","/api/invite/preview",
"/api/login","/api/probe","/api/register","/dashboard",
"/flag.txt","/FLAG","/room-of-decisions","/the-room","/the-room-where-it-happens","/where-it-happens","/war-room/decisions","/boardroom/flag","/decision-room/flag","/situation-room/flag","/control-room/flag"]
paths=list(dict.fromkeys(paths+extra))
print("total paths",len(paths),flush=True)
hits=[]
for i,p in enumerate(paths):
    req=urllib.request.Request(B+p, headers={"Cookie":"ct_session="+TOK,"User-Agent":"Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            st=r.status; body=r.read(400)
    except urllib.error.HTTPError as e:
        st=e.code; body=e.read(400)
    except Exception as e:
        print("ERR",p,str(e)[:80],flush=True); time.sleep(1.5); continue
    if st != 404 or b"404 Not Found" not in body:
        hits.append((st,p,body[:180]))
        print("HIT",st,p,body[:180],flush=True)
    time.sleep(0.42)
print("DONE",len(paths),"hits",len(hits))
