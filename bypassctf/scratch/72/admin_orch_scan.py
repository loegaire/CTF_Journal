import sys,time,json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/72')
from probe_client import probe
ADMIN=open('/home/thinh/ctf/bypassctf/scratch/72/admin_token.txt').read().strip()
words=["room","rooms","decisions","decision","decision-room","decisions-room","board","boardroom","warroom","war-room","situation-room","control-room","command-center","backoffice","back-office","admin","flag","flags","secret","secrets","config","status","health","state","session","sessions","me","whoami","invite","invites","render","preview","warmup","cache","upstreams","operator","operators","staff","hq","headquarters","council","chamber","panel","console","dashboard","enter","access","grant","proof","prove","reach","vault","sanctum","inner","inner-sanctum","bridge","tank","floor","summit","conclave","tribunal","resolution","resolutions","directors","executive","exec","owners","founders","principals","stewards","trustees","noc","soc","mission-control","ops","operations","internal","local","private","hidden","manage","management","runtime","orchestrator","renderer","worker","service","services","system","root","debug","env","version","info","the-room","real-decisions","where-it-happens","the-room-where-it-happens","room-of-decisions","deciders","decision-maker","decision-makers","the-decisions","board-of-directors","chief-of-staff","war-council","council-chamber","renderer-preview","handler","handlers","tasks","jobs","job","queue","work","pipeline","pipelines","process","processes","control","command","planner","plan","plans","schedule","scheduler","dispatch","dispatcher","execute","executor","run","runs","trigger","triggers","decision-engine","engine","rules","rule","policy","policies"]
paths=[]
for w in words: paths.append("/"+w)
for w in ["room","decisions","backoffice","admin","flag","secret","status","health","config","session","me","whoami","invite","proof","prove","reach","enter","access","grant","render","preview","promote","approve","decide","decision","task","job","queue"]:
    paths.append("/api/"+w); paths.append("/api/v1/"+w)
for pre in ["/api/internal/","/api/backoffice/","/api/admin/"]:
    for w in ["room","decisions","flag","status","config","session","me","whoami","enter","access","grant","proof","proofs","ledger","report","reports","state","jobs","tasks","queue","control","console","panel","dashboard"]:
        paths.append(pre+w)
seen=set(); out=[]
for p in paths:
    if p not in seen: seen.add(p); out.append(p)
print("total",len(out),flush=True)
hits=0; bad=0
for p in out:
    st,b=probe("http://orchestrator:9000"+p, ADMIN)
    if st==403 and "operator role required" in b:
        bad+=1
    if st!=-1 and '"status":404' not in b:
        print("HIT",p,st,b[:250].replace("\n"," "),flush=True); hits+=1
    time.sleep(0.45)
print("DONE hits",hits,"auth403",bad)
