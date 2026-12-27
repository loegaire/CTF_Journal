import sys,time,json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/72')
from probe_client import probe, token
OP=token("operator")
words=["room","rooms","decisions","decision","decision-room","decisions-room","boardroom","board-room","warroom","war-room","situation-room","control-room","command-center","backoffice","back-office","admin","flag","secret","secrets","config","status","health","state","session","sessions","me","whoami","invite","invites","render","preview","warmup","cache","upstreams","operator","operators","staff","hq","council","chamber","control","panel","console","dashboard","enter","access","grant","proof","prove","reach","vault","sanctum","inner","inner-sanctum","bridge","tank","floor","summit","conclave","tribunal","resolution","resolutions","directors","executive","exec","owners","founders","principals","stewards","trustees","noc","soc","mission-control","ops","internal","local","private","hidden","manage","management","runtime","orchestrator","renderer","worker","service","services","system","root","debug","env","version","info"]
prefixes=["/internal/","/api/internal/","/_internal/","/__internal/","/internal","/api/internal"]
paths=[]
for pre in prefixes:
    for w in words:
        paths.append(pre.rstrip("/") if pre.rstrip("/").endswith("internal") and False else pre+w)
for w in ["internal","internal-room","internal-decisions","internal-backoffice","internal-admin","internal-flag","internal-config","internal-health","internal-status","internal-state","internal-session","internal-me","internal-whoami","internal-invite","internal-render","internal-preview","internal-warmup","internal-cache","internal-probe","internal-api","internal/","_room","_decisions","_backoffice","__room","__decisions","__backoffice","_admin","__admin","_flag","__flag","local","private","hidden","manage","management","local/room","local/decisions","local/backoffice","localhost","debug/routes","routes","url_map","__routes__","_debug"]:
    paths.append("/"+w)
# also plain thematic via 127.1 (in case direct scan was filtered somehow)
for w in ["room","decisions","backoffice","admin","flag","secret","boardroom","warroom","control-room","situation-room","command-center","hq","executive","vault","sanctum","panel","console"]:
    paths.append("/"+w)
seen=set(); out=[]
for p in paths:
    if p in seen: continue
    seen.add(p); out.append(p)
print("total",len(out),flush=True)
def is404(b):
    return '"status":404' in b and "404 Not Found" in b
for p in out:
    st,b=probe("http://127.1:3000"+p, OP)
    if not is404(b):
        print("HIT",p,"outer",st,"->",b[:300].replace("\n"," "),flush=True)
    time.sleep(0.42)
print("DONE",len(out))
