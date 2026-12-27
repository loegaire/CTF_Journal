import sys,subprocess,time,struct as st
from multiprocessing import Pool
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/31/tools')
import textile
init,files,card=textile.get_files()
ih=bytes(init).hex()
posmap={0:2,1:5,2:11,3:4,4:8,5:14,6:6,7:7,8:13,9:3,10:12,11:10,12:0,13:15,14:9,15:1}
jobs=[]
for ci,cl in enumerate(textile.CLUSTERS):
    pos=posmap[ci]; pref="%02d"%pos
    crcs=[st.unpack('>I',files[n][:4])[0] for n in cl]
    from collections import Counter
    maj=Counter(crcs).most_common(1)[0][0]
    for n,c in zip(cl,crcs):
        jobs.append((n,pref,c))
        if c!=maj: jobs.append((n,pref,maj))
def run(job):
    nm,pref,tgt=job
    rh=files[nm][7:].hex()
    try:
        r=subprocess.run(['./tools/dfsrepair2',rh,ih,pref,str(tgt),'exact','3'],capture_output=True,text=True,timeout=600)
        return (nm,pref,tgt,r.returncode,r.stdout.strip()[:600])
    except subprocess.TimeoutExpired:
        return (nm,pref,tgt,'TIMEOUT','')
if __name__=='__main__':
    with Pool(12) as p:
        for res in p.imap_unordered(run, jobs):
            print("=== %s pref=%s tgt=%s rc=%s :: %s" % res, flush=True)
