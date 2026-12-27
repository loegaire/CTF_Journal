import sys,time,json,urllib.request,urllib.error,concurrent.futures,threading
B="http://20.207.193.56:8796"
ADMIN=open('admin_token.txt').read().strip()
pathfile=sys.argv[1]
paths=[l.strip() for l in open(pathfile) if l.strip() and not l.startswith('#')]
paths=sorted(set(paths))
workers=int(sys.argv[2]) if len(sys.argv)>2 else 48
print("paths",len(paths),"workers",workers,flush=True)
lock=threading.Lock(); done=0; hits=0; errs=0
t0=time.time(); out=open(pathfile+'.hits','a')
def one(p):
    h={"Cookie":"ct_session="+ADMIN,"Authorization":"Bearer "+ADMIN}
    for attempt in range(2):
        try:
            req=urllib.request.Request(B+p,headers=h)
            with urllib.request.urlopen(req,timeout=10) as r: return p,r.status,r.read(300)
        except urllib.error.HTTPError as e:
            return p,e.code,e.read(300)
        except Exception as e:
            last=str(e)[:60]
    return p,-1,last.encode()
def cb(f):
    global done,hits,errs
    p,st,body=f.result()
    with lock:
        done+=1
        if st==-1: errs+=1
        if st!=-1 and st!=404 and b"404 Not Found" not in body:
            hits+=1
            line=f"HIT {st} {p} {body[:200]!r}"
            print(line,flush=True); out.write(line+"\n"); out.flush()
        if done%3000==0:
            print(f"progress {done}/{len(paths)} {round(time.time()-t0,1)}s hits={hits} errs={errs}",flush=True)
start=time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
    futs=[ex.submit(one,p) for p in paths]
    for f in concurrent.futures.as_completed(futs): cb(f)
print("DONE",len(paths),"hits",hits,"errs",errs,"in",round(time.time()-t0,1),flush=True)
