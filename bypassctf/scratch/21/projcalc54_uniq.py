import sys, json, numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('seq53_echoes_answer.txt').read().strip()+"\n"+open('seq53_residue_answer.txt').read().strip()
blocks=chain.get_seq(54,prev)
fd={n:d for n,d in blocks[0][1]}
pj=json.loads(fd['projection.json'])
W=pj['width']; H=pj['height']; MC=3; RT=pj['row_totals']; CT=pj['column_totals']
meas=pj['measurements']; F=pj['faults']
ncell=W*H; nm=len(meas); M=300
base=np.array([int(c) for c in "001001133110210323102001221001303311"])
def build_with_cuts(cuts):
    # vars: x(36) + z(60) + y(72) [2 bits per cell]
    ny=2*ncell
    nv=ncell+nm+ny
    c=np.zeros(nv); c[ncell:ncell+nm]=1
    lb=np.zeros(nv); ub=np.concatenate([np.full(ncell,MC), np.ones(nm), np.ones(ny)])
    rows=[]; lbs=[]; ubs=[]
    def addrow(r,l,u): rows.append(r); lbs.append(l); ubs.append(u)
    for i in range(H):
        r=np.zeros(nv); r[i*W:(i+1)*W]=1; addrow(r,RT[i],RT[i])
    for j in range(W):
        r=np.zeros(nv)
        for i in range(H): r[i*W+j]=1
        addrow(r,CT[j],CT[j])
    for m_i,m in enumerate(meas):
        mask=np.array(m['mask'],dtype=float); rd=m['reading']
        r1=np.zeros(nv); r1[:ncell]=mask; r1[ncell+m_i]=-M; addrow(r1,-np.inf,rd)
        r2=np.zeros(nv); r2[:ncell]=-mask; r2[ncell+m_i]=-M; addrow(r2,-np.inf,-rd)
    # x_k = y0 + 2 y1
    for k in range(ncell):
        r=np.zeros(nv); r[k]=-1; r[ncell+nm+2*k]=1; r[ncell+nm+2*k+1]=2; addrow(r,0,0)
    for cut in cuts:
        r=np.zeros(nv); const=0
        for k in range(ncell):
            b0=cut[k]&1; b1=(cut[k]>>1)&1
            # if found bit==0: y_b; else (1-y_b)
            r[ncell+nm+2*k] = (1 if b0==0 else -1); const += b0
            r[ncell+nm+2*k+1] = (1 if b1==0 else -1); const += b1
        addrow(r, 1-const, np.inf)
    A=np.array(rows)
    res=milp(c=c, constraints=LinearConstraint(A,lbs,ubs), bounds=Bounds(lb,ub), integrality=np.ones(nv),
             options={'time_limit':120})
    return res
cuts=[base]
sols=[]
for it in range(5):
    res=build_with_cuts(cuts)
    print("iter",it,"status",res.status,"fun",res.fun)
    if res.x is None: break
    if res.fun>7+1e-6: print("no more <=7 solutions"); break
    g=res.x[:ncell].round().astype(int)
    cuts.append(g.copy()); sols.append(g.copy())
    print("  grid:", "".join(str(v) for v in g))
    bad=[meas[m_i]['id'] for m_i,m in enumerate(meas) if sum(m['mask'][k]*int(g[k]) for k in range(ncell))!=m['reading']]
    print("  bad:",bad)
print("total solutions found with <=7 violations:",len(sols))
