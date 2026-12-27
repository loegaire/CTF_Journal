import sys,subprocess,time
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/31/tools')
import textile
init,files,card=textile.get_files()
ih=bytes(init).hex()
jobs=[
 ('weaves/002.dat',1893660985),
 ('weaves/042.dat',1893660985),
 ('weaves/018.dat',379885655),
 ('weaves/015.dat',3409359472),
 ('weaves/027.dat',3478223328),
 ('weaves/016.dat',2428929413),
 ('weaves/037.dat',1436405932),
 ('weaves/028.dat',3742087433),
 ('weaves/039.dat',2617874994),
 ('weaves/025.dat',2617874994),
]
for nm,tgt in jobs:
    rh=files[nm][7:].hex()
    t0=time.time()
    try:
        r=subprocess.run(['./tools/dfsrepair2',rh,ih,'??',str(tgt),'exact','3'],capture_output=True,text=True,timeout=280)
        print("=== %s tgt=%d rc=%d t=%.1f" % (nm,tgt,r.returncode,time.time()-t0), flush=True)
        print(r.stdout.strip()[:600], flush=True)
    except subprocess.TimeoutExpired:
        print("=== %s tgt=%d TIMEOUT" % (nm,tgt), flush=True)
