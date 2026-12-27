import sys,time,json
sys.path.insert(0,'.')
from probe_client import probe
ADMIN=open('admin_token.txt').read().strip()
paths=set()
segs=["room","rooms","decisions","decision","backoffice","admin","boardroom","warroom","real","real-decisions","main","current","live","active","open","default","1","the-room","room-where-it-happens","where-it-happens","decision-room","decision-makers","deciders","hq","executive","board"]
for a in ["room","rooms","decisions","decision","backoffice","boardroom","warroom"]:
    for b in segs:
        paths.add(f"/{a}/{b}")
for a in ["room","rooms","decisions","decision","backoffice","boardroom","warroom"]:
    for b in segs[:12]:
        paths.add(f"/api/{a}/{b}")
        paths.add(f"/api/v1/{a}/{b}")
for p in ["/backoffice/decisions/room","/backoffice/room/decisions","/room/decisions/1","/room/decisions/real","/decisions/room/real","/decisions/room/1","/real/decisions","/real/room","/the-room-where-the-real-decisions-happen","/the-room-where-decisions-happen","/room-where-the-real-decisions-happen","/room-where-decisions-happen","/where-the-real-decisions-happen","/where-real-decisions-happen","/the-real-decisions","/decision-room/real","/decision-room/decisions"]:
    paths.add(p)
paths=sorted(paths)
print("total",len(paths),flush=True)
hits=0
for p in paths:
    st,b=probe("http://orchestrator:9000"+p, ADMIN)
    if st!=-1 and '"status":404' not in b and "404 Not Found" not in b:
        print("HIT",p,st,b[:300].replace("\n"," "),flush=True); hits+=1
    time.sleep(0.42)
print("DONE hits",hits)
