import sys, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
import numpy as np
prev=open('/home/thinh/ctf/bypassctf/scratch/21/seq25_chronology_answer.txt').read().strip()+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq25_dispatch_answer.txt').read().strip()
blocks=chain.get_seq(26,prev)
rec,files=blocks[0]; fd={n:d for n,d in files}
p=json.loads(fd['projection.json'])
W=p['width']; H=p['height']; mc=p['max_cell']; rt=p['row_totals']; ct=p['column_totals']; meas=p['measurements']; faults=p['faults']
print("W,H,max_cell",W,H,mc,"row",rt,"col",ct,"nmeas",len(meas),"faults",faults)
N=W*H
# Build equations: totals (12) + projections (60)
E=[]; y=[]; kinds=[]
for r in range(H):
    row=[0]*N
    for c in range(W): row[r*W+c]=1
    E.append(row); y.append(rt[r]); kinds.append(('row',r))
for c in range(W):
    row=[0]*N
    for r in range(H): row[r*W+c]=1
    E.append(row); y.append(ct[c]); kinds.append(('col',c))
for m in meas:
    E.append(m['mask']); y.append(m['reading']); kinds.append(('meas',m['id']))
E=np.array(E,dtype=float); y=np.array(y,dtype=float)
print("E shape",E.shape, "rank", np.linalg.matrix_rank(E))
# RANSAC: always include totals (first 12), pick 24 random measurements
rng=np.random.default_rng(12345)
best=None
for trial in range(50000):
    idx=rng.choice(len(meas), size=24, replace=False)
    rows=list(range(12))+[12+int(i) for i in idx]
    A=E[rows]; b=y[rows]
    if np.linalg.matrix_rank(A)<N: continue
    try: x=np.linalg.solve(A,b)
    except np.linalg.LinAlgError: continue
    xr=np.rint(x)
    if np.max(np.abs(x-xr))>1e-4: continue
    if xr.min()<0 or xr.max()>mc: continue
    # count matches
    res=E[rows[-24:]]@xr - y[rows[-24:]]
    # matches among all 60
    mres=E[12:]@xr - y[12:]
    good=(np.abs(mres)<1e-6)
    ng=int(good.sum())
    if best is None or ng>best[0]:
        best=(ng, xr.astype(int).copy(), good)
        print("trial",trial,"matches",ng,"of",len(meas))
    if ng>=len(meas)-faults:
        break
print("best matches:",best[0],"faults:",len(meas)-best[0])
x=best[1]; good=best[2]
grid=x.reshape(H,W)
print("grid:")
for r in grid: print(" ",list(map(int,r)))
print("row sums",grid.sum(axis=1),"want",rt)
print("col sums",grid.sum(axis=0),"want",ct)
bad=[meas[i]['id'] for i in range(len(meas)) if not good[i]]
print("damaged ids:",bad)
ans="".join(str(v) for v in x)+"|"+",".join(sorted(bad))
print("ANSWER:",ans)
open('/home/thinh/ctf/bypassctf/scratch/21/seq26_projection_answer.txt','w').write(ans)
