import sys,time,json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/72')
from probe_client import probe
ADMIN=open('/home/thinh/ctf/bypassctf/scratch/72/admin_token.txt').read().strip()
words=["room","rooms","decisions","decision","decision-room","decisions-room","board","boardroom","board-room","warroom","war-room","situation-room","control-room","command-center","backoffice","back-office","admin","flag","secret","hq","executive","executive-room","council","chamber","vault","sanctum","inner-sanctum","the-room","the-room-where-it-happens","where-it-happens","real-decisions","room-of-decisions","war-council","council-chamber","board-of-directors","control-plane","ops-room","incident-room","command-room","crisis-room","briefing-room","conference-room","meeting-room","engine-room","machine-room","server-room","preview-room","backroom","backstage","decision-hall","hall-of-decisions","great-room","main-room","inner-room","inner-circle","smoke-filled-room","oval-office","corner-office","c-suite","board-suite","executive-suite","penthouse","ivory-tower","high-command","high-table","top-table","war-table","map-room","wardroom","ready-room","cockpit","helm","wheelhouse","star-chamber","privy-council","caucus","cloakroom","smoking-room","drawing-room","decision-desk","the-board","the-council","the-cabinet","platform","sre","infra","maintainers","core-team","engineering","vote","ballot","override","approve","promote","decide","enter","access","grant","proof","prove","reach","session","me","whoami","status","config","invite","accept","render","preview","warmup","cache","upstreams","operators","staff","console","panel","dashboard"]
paths=[]
for w in words:
    paths.append("/"+w)
for w in ["room","decisions","boardroom","warroom","situation-room","control-room","command-center","backoffice","admin","flag","secret","proof","enter","access","grant","session","me","whoami","status","config","invite","render","preview","ledger","decision","decide","approve","promote","vote","ballot","override"]:
    paths.append("/api/internal/"+w); paths.append("/api/backoffice/"+w); paths.append("/api/admin/"+w); paths.append("/api/"+w)
seen=set(); out=[]
for p in paths:
    if p not in seen: seen.add(p); out.append(p)
print("total",len(out),flush=True)
hits=0
for p in out:
    st,b=probe("http://127.1:3000"+p, ADMIN)
    if st!=-1 and '"status":404' not in b:
        print("HIT",p,st,b[:250].replace("\n"," "),flush=True); hits+=1
    time.sleep(0.42)
print("DONE hits",hits)
