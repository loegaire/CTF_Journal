import urllib.request,urllib.error,concurrent.futures,time
B="http://20.207.193.56:8796"
ADMIN=open('admin_token.txt').read().strip()
names=["app","main","index","bundle","server","api","routes","internal","internal-app","edge","edge-app","backoffice","back-office","backoffice-app","backoffice_admin","admin","admin-app","room","rooms","room-app","decisions","decision","decisions-app","boardroom","warroom","war-room","situation-room","control-room","console","dashboard","panel","control","operator","operators","invite","invite-service","renderer","worker","orchestrator","auth","session","flag","secret","vault","sanctum","hq","executive","proof","key","decision-engine","engine","policy","rules","runtime","config","settings","backoffice.min","admin.min","room.min","decisions.min","app.backoffice","app.admin","app.room","apps","modules","module","chunks","vendor","runtime","manifest","client","site","ui"]
pats=["/static/{n}.js","/static/{n}.js.map","/static/{n}.map","/static/{n}.json","/static/{n}.html","/static/{n}/app.js","/static/{n}/main.js","/static/{n}/index.js","/static/{n}/app.js.map","/static/js/{n}.js","/js/{n}.js","/js/{n}.js.map","/assets/{n}.js","/assets/{n}.js.map","/assets/{n}.map","/{n}.js.map","/{n}.min.js","/static/{n}.min.js","/static/dist/{n}.js","/dist/{n}.js"]
paths=sorted(set(p.format(n=n) for n in names for p in pats))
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
