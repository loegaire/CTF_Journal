import sys,time,json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/72')
from probe_client import probe
hosts="""edge continuum-edge continuum app web frontend backend api gateway proxy nginx operator operators ops console dashboard admin administrator staff backoffice back-office back_office room rooms decision decisions decision-room decisionroom decision_room decisions-room boardroom board-room board_room warroom war-room war_room situation-room situationroom situation_room control-room controlroom control_room command-center commandcenter mission-control hq headquarters exec executive board directors management leadership sanctum inner inner-sanctum room-of-decisions realdecisions theroom continuum-admin continuum-backoffice continuum-room continuum-decisions continuum-internal admin-svc backoffice-svc room-svc decisions-svc svc-backoffice internal intranet intranet-admin corp corporate core nucleus brain council oval-office ovaloffice glassroom glass-room bunker vault chamber portal panel control manage manager opscenter ops-center noc soc crisis-room incident-room incidentroom oncall on-call renderer worker invite invites invite-service invite-svc auth sso idp db redis postgres mysql mongo storage assets static mail smtp""".split()
seen=[]
for h in hosts:
    if h in seen: continue
    seen.append(h)
    st,b=probe(f"http://{h}:80/")
    resolved = "Failed to resolve" not in b and "NameResolutionError" not in b
    print(f"{h:25} resolved={resolved} st={st} {b[:130]!r}", flush=True)
    time.sleep(0.5)
