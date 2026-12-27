import sys,time,json,re
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/72')
from probe_client import probe
ports=set()
for line in open('/home/thinh/ctf/bypassctf/scratch/agents/omp2/web/ports_127_1.log'):
    m=re.match(r'PORT (\d+)',line)
    if m: ports.add(int(m.group(1)))
ports |= {10002,10003,10004,10005,10006,10007,10008,10009,10010,10011,10012,10013,10014,10015,10016,10017,10018,10019,10020,10080,10100,10443,11000,12000,12345,13000,13337,14000,15000,16000,17000,18080,19000,20000,22222,31337,32768,44444,55555,60000,65535,7777,8181,8282,9999}
ports |= set(range(30001,30011)) | set(range(40000,40011)) | set(range(50001,50011))
ports=sorted(ports)
print("retesting",len(ports),"ports",flush=True)
for p in ports:
    st,b=probe(f"http://127.1:{p}/")
    try:
        j=json.loads(b); err=j.get("error",""); inner=j.get("status"); body=(j.get("body") or "")[:120].replace("\n"," ")
    except Exception:
        err=b[:120]; inner=None; body=""
    if "Connection refused" in err or "NewConnectionError" in err:
        pass
    else:
        print(f"OPEN? 127.1:{p} outer={st} inner={inner} body={body!r} err={err[:150]!r}", flush=True)
    time.sleep(0.3)
print("DONE")
