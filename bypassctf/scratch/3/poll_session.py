import sys, time, json
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/3')
from api import post
start=time.time()
out=open('/home/thinh/ctf/bypassctf/scratch/3/poll.log','a')
while time.time()-start < 600:
    try:
        c,d=post("/sanity/api/session", {})
        rec={"t": round(time.time()-start,1), "http": c, "d": d}
    except Exception as e:
        rec={"t": round(time.time()-start,1), "err": str(e)}
    out.write(json.dumps(rec, ensure_ascii=False)+"\n"); out.flush()
    time.sleep(10)
