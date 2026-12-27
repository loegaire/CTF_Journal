import urllib.request,urllib.error,concurrent.futures,time
B="http://20.207.193.56:8796"
ADMIN=open('admin_token.txt').read().strip()
words="""strategy strategic planning plan planner ruling verdict judgment judgement decree edict directive mandate quorum referendum resolution resolutions ruling-room verdict-room judgment-room judgement-room decree-room edict-room directive-room mandate-room quorum-room referendum-room resolution-room strategy-room planning-room war-planning campaign-room decision-making decisionmaking decision-maker decisionmakers decision-makers decider deciders deciding decide decides adjudicate adjudication adjudicator arbiter arbitration arbitrator mediation mediator tribunal tribunals tribunal-room court courtroom court-room chambers chamber judge judges justice justices bench the-bench jury jury-room grand-jury panel panel-room hearing hearing-room trial trial-room docket docket-room robing-room parliament parliamentary parliamentary-chamber legislature legislative congress congressional congress-hall senate senate-chamber senate-room house-of-representatives house-of-lords house-of-commons commons commons-chamber upper-house lower-house chamber-of-deputies diet duma knesset bundestag parliament-hall speaker speakers-chair woolsack dispatch-box conclave junta chancery curia synod consistory presbytery politburo presidium presidium-room central-committee standing-committee steering-committee war-cabinet war-council council-of-war privy-council security-council national-security-council cabinet-office cabinet-room oval-office sit-room sitroom war-room boardroom board-room directors trustees governors regents executive-board executive-session closed-session private-session behind-closed-doors closed-door high-command high-command-room command-center command-post headquarters head-office home-office corner-office penthouse c-suite ivory-tower inner-sanctum sanctum vault war-table map-table round-table top-table high-table big-table back-room backroom smoke-filled-room room-where-decisions-are-made where-decisions-are-made decisions-are-made where-the-real-decisions-are-made room-where-the-real-decisions-are-made the-room-where-the-real-decisions-are-made meeting-of-the-board board-meeting boardroom-meeting decision-session decision-making-room decision-making-hall decision-hall decision-arena decision-forum decision-council decision-committee decision-panel decision-board ruling-chamber verdict-chamber judgment-chamber""".split()
words=sorted(set(words))
prefixes=["/","/api/","/backoffice/","/api/backoffice/","/room/","/api/room/","/decisions/","/api/decisions/"]
paths=sorted(set(p+w for p in prefixes for w in words))
print("words",len(words),"paths",len(paths),flush=True)
def get(p):
    req=urllib.request.Request(B+p,headers={"Cookie":"ct_session="+ADMIN,"Authorization":"Bearer "+ADMIN})
    for _ in range(2):
        try:
            with urllib.request.urlopen(req,timeout=12) as r: return p,r.status,r.read(200)
        except urllib.error.HTTPError as e: return p,e.code,e.read(200)
        except Exception: time.sleep(0.3)
    return p,-1,b""
hits=0
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
    for p,st,b in ex.map(get,paths):
        if st!=-1 and st!=404 and b"404 Not Found" not in b:
            hits+=1; print("HIT",st,p,repr(b[:160]),flush=True)
print("DONE hits",hits,flush=True)
