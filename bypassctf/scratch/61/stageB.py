import pickle,numpy as np,time
from collections import defaultdict
passes=pickle.load(open('scratch/61/passes.pkl','rb'))
bybank=defaultdict(dict)
for p,v in passes.items(): bybank[v['b']][v['r']]=v
allS={}; fails=[]; t0=time.time()
for b in range(24):
    recs=[bybank[b][r] for r in range(10)]
    M=[np.zeros((10,8),dtype=complex) for _ in range(3)]
    for r,v in enumerate(recs):
        for t in range(3):
            for s in range(8):
                a,c=v['M'][t][s]; M[t][r,s]=complex(a,c)
    Y=np.full((10,8192),np.nan+1j*np.nan,dtype=complex)
    for r,v in enumerate(recs):
        for n,(I,Q) in enumerate(v['obs']):
            if (I,Q)!=(32767,32767): Y[r,n]=complex(I,Q)
    live_mask=~np.isnan(Y.real)
    S=np.zeros((8,8192),dtype=complex)
    invcache={}
    for n in range(8192):
        live=np.where(live_mask[:,n])[0]
        if len(live)<8:
            fails.append((b,n,'live<8',len(live))); break
        key=tuple(live[:8])
        inv=invcache.get(key)
        if inv is None:
            try:
                inv=np.linalg.inv(M[0][list(key)])
                invcache[key]=inv
            except np.linalg.LinAlgError:
                # try pinv on all live
                inv=np.linalg.pinv(M[0][live])
                invcache[key]=('pinv',inv)
        R=Y[:,n].copy()
        if n>=1: R=R-M[1]@S[:,n-1]
        if n>=2: R=R-M[2]@S[:,n-2]
        if isinstance(inv,tuple): s=inv[1]@R[live]
        else: s=inv@R[list(key)]
        sr=np.rint(s.real); si=np.rint(s.imag)
        se=sr+1j*si
        # exact check on live rows using rounded R
        pred=M[0]@se
        Rr=np.rint(R.real)+1j*np.rint(R.imag)
        if np.max(np.abs(pred[live]-Rr[live]))>0.05:
            fails.append((b,n,'mismatch',float(np.max(np.abs(pred[live]-Rr[live]))),len(live))); break
        if np.max(np.abs(s.real-sr))>0.05 or np.max(np.abs(s.imag-si))>0.05:
            fails.append((b,n,'nonint',float(np.max(np.abs(s.real-sr))),float(np.max(np.abs(s.imag-si))))); break
        S[:,n]=se
    allS[b]=S
    if b%4==0 or fails: print('bank',b,'done elapsed',round(time.time()-t0,1),'fails',len(fails),flush=True)
    if fails: break
print('fails',fails[:10])
print('elapsed',time.time()-t0)
np.savez('scratch/61/S_all.npz', **{f'S{b}':allS[b] for b in allS})
print('saved banks',len(allS))
