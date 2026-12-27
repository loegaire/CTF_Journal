import sys,time,json,urllib.request,urllib.error,concurrent.futures,threading
B="http://20.207.193.56:8796"
ADMIN=open('admin_token.txt').read().strip()
pathfile=sys.argv[1]
paths=[l.strip() for l in open(pathfile) if l.strip() and not l.startswith('#')]
paths=sorted(set(paths))
workers=int(sys.argv[2]) if len(sys.argv)>2 else 16
print("paths",len(paths),"workers",workers,flush=True)
out=open(pathfile+'.ohits','a')
lock=threading.Lock(); done=0; hits=0; errs=0
t0=time.time()
def one(p):
    url="http://orchestrator:9000"+p
    body=json.dumps({"url":url}).encode()
    hdr={"Content-Type":"application/json","Cookie":"ct_session="+ADMIN}
    for attempt in range(5):
        try:
            req=urllib.request.Request(B+"/api/probe",data=body,headers=hdr)
            with urllib.request.urlopen(req,timeout=25) as r:
                raw=r.read().decode(errors="replace")
            try: j=json.loads(raw)
            except Exception: time.sleep(0.4); continue
            if not isinstance(j,dict):
                time.sleep(0.4); continue
            if "error" in j:
                e=str(j["error"])
                if "operator role required" in e or "timed out" in e.lower():
                    time.sleep(0.4); continue
                return p,"err","fetch: "+e[:120]
            st=j.get("status"); b=j.get("body","") or ""
            if st==404 and "404 Not Found" in b: return p,"miss",""
            if st is None: return p,"err","no status "+str(j)[:120]
            return p,"hit",f"st={st} {b[:300]}"
        except urllib.error.HTTPError as e:
            raw=e.read().decode(errors="replace")
            if e.code==403: time.sleep(0.4); continue
            time.sleep(0.4); continue
        except Exception as e:
            time.sleep(0.4); continue
    return p,"err","retries exhausted"
def cb(f):
    global done,hits,errs
    p,kind,info=f.result()
    with lock:
        done+=1
        if kind=="hit":
            hits+=1
            line=f"HIT {p} {info}"
            print(line,flush=True); out.write(line+"\n"); out.flush()
        elif kind=="err":
            errs+=1
            if errs<=20: print("ERR",p,info,flush=True)
        if done%500==0:
            print(f"progress {done}/{len(paths)} {round(time.time()-t0,1)}s hits={hits} errs={errs}",flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
    futs=[ex.submit(one,p) for p in paths]
    for f in concurrent.futures.as_completed(futs): cb(f)
print("DONE",len(paths),"hits",hits,"errs",errs,"in",round(time.time()-t0,1),flush=True)
