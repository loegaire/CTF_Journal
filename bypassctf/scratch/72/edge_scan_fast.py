import sys,time,re,json,urllib.request,urllib.error,concurrent.futures,threading
B="http://20.207.193.56:8796"
ADMIN=open('admin_token.txt').read().strip()
mode=sys.argv[1] if len(sys.argv)>1 else "base"
base="/home/thinh/SecLists/Discovery/Web-Content/"
words=set()
for fn in ['common.txt','raft-small-directories.txt','raft-small-words.txt']:
    for line in open(base+fn,errors='ignore'):
        w=line.strip()
        if w and not w.startswith('#') and ' ' not in w and re.fullmatch(r'[A-Za-z0-9._\-/]+',w):
            words.add(w.strip('/'))
extras=set("""room rooms decisions decision boardroom board-room board_room warroom war-room war_room situation-room situationroom control-room controlroom command-center commandcenter backoffice back-office back_office backroom back-room secretariat board-of-directors board_of_directors boardofdirectors war-council war_council council-chamber executive-room executives inner-sanctum inner_sanctum ivory-tower penthouse corner-office c-suite control-plane control_plane controlplane decision-room decision_room decisionroom decision-hall decisions-room room-where-it-happens where-it-happens the-room-where-it-happens real-decisions real_decisions realdecisions where-the-real-decisions-happen room-where-the-real-decisions-happen the-room theroom situation_room situationroom warroom war_room boardroom1 boardroom-1 board-room-1 room-101 room101 hq headquarters head-office head_office headoffice home-office nerve-center nerve_center nervecentre mission-control mission_control missioncontrol ops-room ops_room opscenter operations-center operations_center command-center command_center commandcenter command-post command_post commandpost high-command high_command highcommand war-table war_table wartable map-room map_room maproom chart-room chart_room ready-room ready_room readyroom wardroom ward-room ward_room cockpit helm bridge the-bridge the_bridge bridge-room flag-room flag_room flagroom flagroom""".split())
words |= extras
print("words",len(words),flush=True)
if mode=="base":
    paths=["/"+w for w in sorted(words)]
elif mode=="prefixed":
    prefixes=["/api/","/api/v1/","/backoffice/","/internal/","/room/","/decisions/","/admin/","/api/backoffice/","/api/internal/","/api/room/","/api/decisions/","/api/admin/"]
    bs=set()
    for fn in ['common.txt','raft-small-directories.txt']:
        for line in open(base+fn,errors='ignore'):
            w=line.strip()
            if w and not w.startswith('#') and ' ' not in w and re.fullmatch(r'[A-Za-z0-9._\-/]+',w): bs.add(w.strip('/'))
    bs |= extras
    paths=[p+w for p in prefixes for w in sorted(bs)]
elif mode=="prefixwords":
    prefixes=["/api/","/backoffice/","/internal/","/room/","/decisions/"]
    paths=[p+w for p in prefixes for w in sorted(words)]
paths=sorted(set(paths))
print("paths",len(paths),flush=True)
lock=threading.Lock()
stats={"200":0,"3xx":0,"4xx":0,"err":0,"hits":0,"done":0}
errs=[]
def one(p):
    h={"Cookie":"ct_session="+ADMIN,"Authorization":"Bearer "+ADMIN}
    for attempt in range(2):
        try:
            req=urllib.request.Request(B+p,headers=h)
            with urllib.request.urlopen(req,timeout=12) as r:
                return p,r.status,r.read(300)
        except urllib.error.HTTPError as e:
            return p,e.code,e.read(300)
        except Exception as e:
            last=str(e)[:80]
    return p,-1,last.encode()
t0=time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=64) as ex:
    for p,st,body in ex.map(one,paths,chunksize=8):
        with lock:
            stats["done"]+=1
            if st==-1: stats["err"]+=1
            elif st==200: stats["200"]+=1
            elif 300<=st<400: stats["3xx"]+=1
            else: stats["4xx"]+=1
            if st not in (404,404) and st!=-1 and b"404 Not Found" not in body:
                stats["hits"]+=1
                print(f"HIT {st} {p} {body[:200]!r}",flush=True)
            if stats["done"]%2000==0:
                print(f"progress {stats['done']}/{len(paths)} {round(time.time()-t0,1)}s stats={stats}",flush=True)
print("DONE",stats,"in",round(time.time()-t0,1),flush=True)
