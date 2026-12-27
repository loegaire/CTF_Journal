import sys,time,urllib.request,urllib.error
B="http://20.207.193.56:8796"
TOK=open('/home/thinh/ctf/bypassctf/scratch/72/admin_token.txt').read().strip()
theme=["backroom","back-room","back_room","backstage","control-plane","controlplane","control_plane","control-center","controlcenter","control_center","dispatch","dispatch-center","dispatchcenter","dispatch_center","dispatch-room","master-control","mastercontrol","master-control-room","mcr","grid-control","gridcontrol","scada","scada-room","operations-center","operationscenter","opscenter","ops-center","ops_center","ops-control","incident-room","incidentroom","incident_room","incident-command","incident-command-center","command-room","commandroom","command_room","command-center","commandcenter","command_center","situationroom","situation_room","crisis-room","crisisroom","crisis-management","crisismanagement","crisis-center","board-room","board_room","board-of-directors","directors-room","directorsroom","executive-room","executiveroom","exec-room","csuite","c_suite","c-suite","corner-office","corneroffice","theroom","the_room","the-room-where-the-real-decisions-happen","where-decisions-happen","wheredecisionshappen","decision-center","decisioncenter","decision_center","decide","decider","real-decisions","realdecisions","real_decisions","smoke-filled-room","smokefilledroom","smoke_room","innercircle","inner-circle","war-council","warcouncil","council-chamber","councilchamber","chamber","cabinet","oval-office","ovaloffice","secure-room","secureroom","secure_room","vault-room","strongroom","strong-room","engine-room","engineroom","engine_room","machine-room","machineroom","machine_room","server-room","serverroom","server_room","briefing-room","briefingroom","meeting-room","meetingroom","meeting_room","conference-room","conferenceroom","conference_room","preview","renderer-preview","renderer-preview-seed","preview-room","room-preview","cache","warmup","cache-warmup","cachewarmup","healthcheck","health-check","operator-tools","operator-console","opconsole","op-console","backoffice-admin","backofficeadmin","backoffice_admin","preview/room","room/preview"]
paths=["/"+w for w in theme]
top=["decisions","room","backroom","back-office","backoffice","control-plane","control-room","boardroom","warroom","situation-room","command-center","ops-room","admin","internal","the-room","decision-room","executive-room","crisis-room","incident-room","chamber"]
paths += ["/api/"+w for w in top]
paths += ["/api/v1/"+w for w in ["decisions","room","backoffice","control-plane","boardroom","admin","flag"]]
paths += ["/dashboard/"+w for w in ["room","decisions","backoffice","admin","control","boardroom","warroom","flag","tools","panel","settings"]]
paths += ["/console/"+w for w in ["room","decisions","backoffice","admin","flag"]]
paths += ["/ops/"+w for w in ["room","decisions","backoffice","admin","flag"]]
paths += ["/orchestrator","/orchestrator/health","/orchestrator/config","/orchestrator/room","/orchestrator/decisions","/renderer","/renderer/health","/renderer/config","/renderer/room","/upstream","/upstreams","/upstream/orchestrator","/proxy/orchestrator","/api/orchestrator","/api/orchestrator/config","/api/renderer/config","/internal-app","/internal-app/health","/internal-app/config","/admin/orchestrator/config","/api/admin/orchestrator/config","/api/admin/config"]
paths=list(dict.fromkeys(paths))
print("total",len(paths),flush=True)
for p in paths:
    req=urllib.request.Request(B+p, headers={"Cookie":"ct_session="+TOK})
    try:
        with urllib.request.urlopen(req, timeout=10) as r: st=r.status; body=r.read(300)
    except urllib.error.HTTPError as e: st=e.code; body=e.read(300)
    except Exception as e:
        print("ERR",p,str(e)[:60],flush=True); time.sleep(1.2); continue
    if st!=404 and b"404 Not Found" not in body:
        print("HIT",st,p,len(body),body[:200],flush=True)
    time.sleep(0.6)
print("DONE")
