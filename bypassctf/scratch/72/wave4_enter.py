import sys,time,json,urllib.request,urllib.error
B="http://20.207.193.56:8796"
TOK=open('/home/thinh/ctf/bypassctf/scratch/72/admin_token.txt').read().strip()
paths=[]
rooms=["room","decisions","backoffice","admin","boardroom","warroom","control-room","situation-room","command-center","decision-room","executive","chamber","council","hq","internal","ops-room","the-room"]
for r in rooms:
    for a in ["accept","enter","join","access","redeem","claim","unlock","admit","grant"]:
        paths.append(f"/api/{r}/{a}")
        paths.append(f"/{r}/{a}")
# targeted extras
paths += ["/api/room/accept","/api/room/enter","/api/decisions/accept","/api/decisions/enter","/api/backoffice/accept","/api/backoffice/enter",
"/api/invite/room","/api/invite/decisions","/api/invite/backoffice","/api/invite/enter","/api/invite/join","/api/invite/room/accept","/api/invite/decisions/accept",
"/invite/room","/invite/decisions","/invite/backoffice","/invite/enter","/invite/join",
"/enter-room","/api/enter-room","/room-entry","/api/room-entry","/admit","/api/admit","/access","/api/access","/grant","/api/grant","/gate","/api/gate","/unlock","/api/unlock","/redeem","/api/redeem","/claim","/api/claim",
"/enter","/api/enter","/join","/api/join","/admission","/api/admission","/authorize","/api/authorize"]
# dedupe preserving order, exclude already-known accept endpoints
seen=set(); out=[]
for p in paths:
    if p in seen: continue
    seen.add(p)
    if p in ("/api/invite/accept",): continue
    out.append(p)
print("total",len(out),flush=True)
def get(path):
    req=urllib.request.Request(B+path, headers={"Cookie":"ct_session="+TOK})
    try:
        with urllib.request.urlopen(req, timeout=10) as r: return r.status, r.read(300)
    except urllib.error.HTTPError as e: return e.code, e.read(300)
    except Exception as e: return -1, str(e)[:80].encode()
for p in out:
    st,body=get(p)
    if st!=404 and b"404 Not Found" not in body and st!=-1:
        print("HIT",st,p,len(body),body[:200],flush=True)
    time.sleep(0.55)
print("DONE")
