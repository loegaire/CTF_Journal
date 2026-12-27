import sys, numpy as np
sys.path.insert(0,'scratch/10')
from vcd import parse_vcd

def runs_of(fn,ch):
    names,ev=parse_vcd(fn); e=ev[ch]
    runs=[]
    for k in range(1,len(e)):
        runs.append((int(e[k-1][1]), e[k][0]-e[k-1][0], e[k-1][0]))
    return runs[1:]

def fit_U(runs, U0, deg=2, iters=8):
    # time in ns, fit U(t) = sum c_j (t/1e9)^j
    T=np.array([t for v,dt,t in runs],float)
    DT=np.array([dt for v,dt,t in runs],float)
    # local estimate by chunks
    nch=12
    bounds=np.linspace(0,len(runs),nch+1,dtype=int)
    Uloc=np.full(len(runs),U0)
    for c in range(nch):
        a,b=bounds[c],bounds[c+1]
        pts=[(DT[i],T[i]) for i in range(a,b) if DT[i]<12*U0]
        U=U0
        for _ in range(15):
            ns=[max(1,round(dt/U)) for dt,t in pts]
            U=sum(n*dt for (dt,t),n in zip(pts,ns))/sum(n*n for n in ns)
        Uloc[a:b]=U
    for it in range(iters):
        n=np.maximum(1,np.round(DT/Uloc))
        mask=(n<=16)&(DT<20*U0)
        # remove giant gaps
        x=T/1e9
        A=np.vander(x[mask],deg+1,increasing=True)
        # weighted LS: dt ~ n*U(t) -> dt/n = U(t)
        y=DT[mask]/n[mask]
        coef,*_=np.linalg.lstsq(A,y,rcond=None)
        Uloc=np.polyval(coef[::-1], x)
        res=y-np.polyval(coef[::-1],x[mask])
    return coef,Uloc,mask,n,res

if __name__=='__main__':
    for fn,ch,T0 in [('artifacts/extracted/10/scope-1.vcd','ch0',4900),('artifacts/extracted/10/scope-2.vcd','ch1',2450)]:
        runs=runs_of(fn,ch)
        coef,Uloc,mask,n,res=fit_U(runs,T0)
        print(fn,'coef',coef,'median abs res ns',np.median(np.abs(res)),'p99',np.percentile(np.abs(res),99),'n bad(mask)',(~mask).sum())
        print(' U start',Uloc[0],'U end',Uloc[-1])
