import sys,time,urllib.request,urllib.error
B="http://20.207.193.56:8796"
TOK=open('/home/thinh/ctf/bypassctf/scratch/72/admin_token.txt').read().strip()
hosts=["backoffice","backoffice.continuum.local","admin.continuum.local","room","decisions","boardroom","warroom","situation-room","internal.continuum.local","continuum-backoffice","orchestrator","continuum"]
paths=["/dashboard","/room","/backoffice","/decisions","/admin"]
def get(path, headers):
    req=urllib.request.Request(B+path, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as r: return r.status, r.read(400)
    except urllib.error.HTTPError as e: return e.code, e.read(400)
    except Exception as e: return -1, str(e).encode()[:100]
for h in hosts:
    for p in paths:
        st,body=get(p, {"Host":h,"Cookie":"ct_session="+TOK})
        if st!=404 and b"404 Not Found" not in body:
            print("HIT",h,p,st,body[:180],flush=True)
        time.sleep(0.35)
for h in hosts:
    for p in ["/room","/backoffice","/dashboard"]:
        st,body=get(p, {"X-Forwarded-Host":h,"X-Forwarded-Proto":"http","Cookie":"ct_session="+TOK})
        if st!=404 and b"404 Not Found" not in body:
            print("XFH HIT",h,p,st,body[:180],flush=True)
        time.sleep(0.35)
print("DONE hostpaths2")
