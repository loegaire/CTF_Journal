import json, numpy as np, random, sys
j=json.load(open('note16.json'))['evidence'][0]['json']
imp=np.array(j['impulses'],dtype=np.float64); N=len(imp)
readings=sorted(j['readings'],key=lambda r:r['tick'])
ticks=np.array([r['tick'] for r in readings],dtype=np.int64); sens=np.array([r['sensor'] for r in readings],dtype=np.float64)
def basis(d, sh, N):
    # returns arrays a,b,c for X after tick t (t=0..N-1) where state at tick -1 is (x0,v0)
    a=np.zeros(N); b=np.zeros(N); c=np.zeros(N)
    ax,av=1.0,0.0; bx,bv=0.0,1.0; cx,cv=0.0,0.0
    for t in range(N):
        im=imp[t+sh] if 0<=t+sh<N else 0.0
        # linear drag -x/d
        av += -ax/d
        ax += av
        bv += -bx/d
        bx += bv
        cv += im - cx/d
        cx += cv
        a[t]=ax; b[t]=bx; c[t]=cx
    return a,b,c

def ransac_fit(A, y, iters=800, tol=5.0, rng=None):
    # fit y = A @ p (3 params) with RANSAC
    n=len(y); best=None; best_in=None
    for _ in range(iters):
        idx=rng.choice(n, 4, replace=False)
        try:
            p,_,_,_=np.linalg.lstsq(A[idx], y[idx], rcond=None)
        except Exception: continue
        res=np.abs(A@p - y)
        inl=res<tol
        cnt=inl.sum()
        if best is None or cnt>best:
            best=cnt; best_in=inl; best_p=p
    if best_in is not None and best_in.sum()>=3:
        p,_,_,_=np.linalg.lstsq(A[best_in], y[best_in], rcond=None)
        res=np.abs(A@p - y)
        # iterate inliers
        for _ in range(5):
            inl=res<tol
            if inl.sum()<3: break
            p,_,_,_=np.linalg.lstsq(A[inl], y[inl], rcond=None)
            res=np.abs(A@p - y)
        return p,res,inl
    return None,None,None

rng=np.random.default_rng(42)
for d in (12,48):
    for sh in (-1,0,1):
        a,b,c=basis(d,sh,N)
        for k in (-3,-2,-1,0,1,2,3):
            m=ticks+k
            if m.min()<0 or m.max()>=N: continue
            for g in (2,3,5):
                A=np.vstack([a[m], b[m], np.ones(len(m))]).T
                y=sens - g*c[m]
                p,res,inl=ransac_fit(A,y,iters=300,tol=8.0,rng=rng)
                if p is None: continue
                score=len(res[res<8.0]) if res is not None else 0
                # count residuals under various tolerances
                c10=int((res<10).sum()); c30=int((res<30).sum())
                if c30>=24 or c10>=24:
                    print('d',d,'sh',sh,'k',k,'g',g,'x0',round(p[0]/g,1),'v0',round(p[1]/g,1),'bias',round(p[2],1),'inl8',score,'inl10',c10,'inl30',c30,flush=True)
