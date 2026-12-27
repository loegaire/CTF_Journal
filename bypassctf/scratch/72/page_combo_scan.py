import urllib.request,urllib.error,concurrent.futures,time
B="http://20.207.193.56:8796"
ADMIN=open('admin_token.txt').read().strip()
segs=["backoffice","back-office","admin","internal","room","decisions","boardroom","war-room","ops","console","staff","hq","control","executive","operator","operators","oncall","incident","incident-room","situation-room","control-room","command-center","noc","soc","platform","sre","infra","core","home","portal","manage"]
subs=["dashboard","home","index","panel","console","admin","overview","main","default","start","welcome","hub","center","page","ui","app","manage","settings","tools","portal","room","rooms","decisions","flag","status","config","me","whoami","session","enter","access"]
paths=sorted(set("/"+a+"/"+b for a in segs for b in subs))
print("paths",len(paths),flush=True)
def get(p):
    req=urllib.request.Request(B+p,headers={"Cookie":"ct_session="+ADMIN,"Authorization":"Bearer "+ADMIN})
    for _ in range(2):
        try:
            with urllib.request.urlopen(req,timeout=12) as r: return p,r.status,r.read(200)
        except urllib.error.HTTPError as e: return p,e.code,e.read(200)
        except Exception: time.sleep(0.3)
    return p,-1,b""
hits=0
with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
    for p,st,b in ex.map(get,paths):
        if st!=-1 and st!=404 and b"404 Not Found" not in b:
            hits+=1; print("HIT",st,p,repr(b[:150]),flush=True)
print("DONE hits",hits,flush=True)
