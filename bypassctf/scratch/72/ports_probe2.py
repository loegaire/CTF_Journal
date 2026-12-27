import sys,time,json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/72')
from probe_client import probe
ports=[80,443,1080,1433,1521,2049,2375,2376,3000,3001,3002,3306,3389,4000,4001,4369,4444,5000,5001,5432,5601,5672,5900,5984,6379,6443,7000,7001,7070,7343,7460,7474,7856,8000,8001,8008,8080,8081,8082,8088,8090,8161,8200,8443,8500,8888,8983,9000,9001,9042,9090,9091,9092,9100,9200,9300,10000,10001,10250,11211,15672,27017,28017,30000,50000,50051]
hosts=["127.1","orchestrator"]
for h in hosts:
    for p in ports:
        st,b=probe(f"http://{h}:{p}/")
        try:
            j=json.loads(b); err=j.get("error",""); inner=j.get("status"); body=j.get("body","")[:100]
        except Exception:
            err=b[:100]; inner=None; body=""
        if "Connection refused" in err or "NewConnectionError" in err:
            kind="REFUSED"
        elif "NameResolutionError" in err:
            kind="DNSFAIL"
        else:
            kind="RESP"
        if kind!="REFUSED":
            print(f"{h}:{p:<6} outer={st} kind={kind} inner={inner} body={body!r} err={err[:120]!r}", flush=True)
        time.sleep(0.42)
    print(f"DONE {h}", flush=True)
