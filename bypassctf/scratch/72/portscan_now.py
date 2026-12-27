import sys,time,json,urllib.request,urllib.error,concurrent.futures
sys.path.insert(0,'.')
from probe_client import token
B="http://20.207.193.56:8796"
ADMIN=open('admin_token.txt').read().strip()
ports=sorted(set([80,443,1080,3000,3001,3002,3003,3004,3005,4000,4001,5000,5001,5002,5003,5004,5005,5432,6379,7000,7001,8000,8001,8002,8003,8004,8005,8080,8081,8082,8083,8084,8085,8086,8087,8088,8089,8090,8443,8888,8889,9000,9001,9002,9003,9004,9005,9006,9007,9008,9009,9010,9090,9091,9092,9093,9094,9095,9100,9200,10000,10001,12345,13337,18080,20000,27017,31337,50000,50051]))
hosts=["127.1","continuum"]
def one(args):
    h,p=args
    url=f"http://{h}:{p}/"
    req=urllib.request.Request(B+"/api/probe", data=json.dumps({"url":url}).encode(),
        headers={"Content-Type":"application/json","Cookie":"ct_session="+ADMIN})
    try:
        with urllib.request.urlopen(req, timeout=30) as r: st=r.status; b=r.read().decode(errors="replace")
    except urllib.error.HTTPError as e: st=e.code; b=e.read().decode(errors="replace")
    except Exception as e: return h,p,-1,str(e)[:120]
    try:
        j=json.loads(b); err=j.get("error","") or ""; inner=j.get("status"); body=(j.get("body") or "")[:80]
    except Exception: err=b[:120]; inner=None; body=""
    if "Connection refused" in err: kind="REFUSED"
    elif "Failed to resolve" in err: kind="DNSFAIL"
    elif "timed out" in err.lower() or "Timeout" in err: kind="TIMEOUT"
    elif "blocked" in err: kind="BLOCKED"
    else: kind="RESP"
    return h,p,kind,(st,inner,body,err[:100])
jobs=[(h,p) for h in hosts for p in ports]
print("jobs",len(jobs),flush=True)
amb=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
    for h,p,kind,info in ex.map(one,jobs):
        if kind!="REFUSED":
            print(f"{h}:{p} {kind} {info}",flush=True)
            if kind in ("TIMEOUT","ERR"): amb.append((h,p))
print("ambiguous",len(amb),amb,flush=True)
