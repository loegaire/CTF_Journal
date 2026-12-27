import time,urllib.request,urllib.error
B="http://20.207.193.56:8796"
ADMIN=open('/home/thinh/ctf/bypassctf/scratch/72/admin_token.txt').read().strip()
prefixes=["/api/release/","/api/releases/","/api/channel/","/api/channels/","/api/deploy/","/api/rollout/","/api/promote/","/api/build/","/api/builds/","/api/version/","/api/versions/","/api/preview/","/api/canary/"]
words=["promote","approve","approval","cut","ship","deploy","rollout","ga","stable","current","live","switch","set","publish","status","config","history","list","preview","canary","channel","channels","release","releases","build","builds","plan","decision","decisions","room","flag","promote-to-ga","promote_to_ga","verify","check","advance","advance-channel","set-channel","set_channel","switch-channel","decide","grant","enter"]
ones=["promote","approve","approvals","approval","cut","cut-release","cut_release","ship","deploy","deployment","rollout","publish","release-notes","promote-to-ga","promotion","promotions","set-channel","switch-channel","advance","ga"]
paths=[]
for pre in prefixes:
    for w in words: paths.append(pre+w)
for o in ones: paths.append("/"+o); paths.append("/api/"+o)
seen=set(); out=[]
for p in paths:
    if p not in seen: seen.add(p); out.append(p)
print("total",len(out),flush=True)
def get(p):
    req=urllib.request.Request(B+p, headers={"Cookie":"ct_session="+ADMIN})
    try:
        with urllib.request.urlopen(req, timeout=12) as r: return r.status, r.read(300)
    except urllib.error.HTTPError as e: return e.code, e.read(300)
    except Exception as e: return -1, str(e)[:80].encode()
hits=0
for p in out:
    st,b=get(p)
    if st!=404 and b"404 Not Found" not in b and st!=-1:
        print("HIT",st,p,len(b),b[:250],flush=True); hits+=1
    time.sleep(0.42)
print("DONE hits",hits)
