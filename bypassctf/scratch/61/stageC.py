import numpy as np,json,time
z=np.load('scratch/61/S_all.npz')
Fs=24000; N=8192
lattice=[1,16,256,4096]
def fit_source(S, d, clock, rho):
    # collect live adjacent pairs (both nonzero)
    a=S[:-1]; b=S[1:]
    mask=(np.abs(a)>0)&(np.abs(b)>0)
    n=np.nonzero(mask)[0]
    dphi=np.angle(b[mask]*np.conj(a[mask]))
    f=dphi/(2*np.pi)*Fs
    x=n/N
    u=x+clock*x*(1-x)/16
    y=f*(1+rho*u/4)
    # fit degree d polynomial in u: ascending
    A=np.vstack([u**k for k in range(d+1)]).T
    co,res,rank,sv=np.linalg.lstsq(A,y,rcond=None)
    co=list(co)
    # snap
    snap=[round(co[k]/lattice[k])*lattice[k] for k in range(d+1)]
    pred=A@np.array(snap,dtype=float)
    rms=float(np.sqrt(np.mean((y-pred)**2)))
    maxerr=float(np.max(np.abs(y-pred)))
    snapdist=[abs(co[k]-snap[k]) for k in range(d+1)]
    return co,snap,rms,maxerr,snapdist,len(n)
results={}; summaries={}
for b in range(24):
    if b<8: d=2; rhos=[0]
    elif b<16: d=3; rhos=[0]
    else: d=3; rhos=[1,2,3]
    cand_stats=[]
    for clock in range(-3,4):
        for rho in rhos:
            tot_rms=0; max_snapdist=0; allsnap=[]; allfloat=[]; rmslist=[]
            for s in range(8):
                co,snap,rms,maxerr,sd,count=fit_source(z[f'S{b}'][s],d,clock,rho)
                allsnap.append(snap); allfloat.append(co); rmslist.append(rms); max_snapdist=max(max_snapdist,max(sd))
            score=sum(rmslist)
            cand_stats.append((score,clock,rho,max_snapdist,rmslist,allsnap,allfloat))
    cand_stats.sort(key=lambda x:x[0])
    best=cand_stats[0]
    score,clock,rho,maxsd,rmslist,allsnap,allfloat=best
    results[b]={'d':d,'clock':clock,'rho':rho,'coeffs':allsnap,'rms':rmslist,'max_snapdist':maxsd,'float':allfloat}
    print(f'bank {b:2d} d={d} -> clock={clock:+d} rho={rho} score={score:.3f} maxsnapdist={maxsd:.3f} rmsmax={max(rmslist):.3f}')
    if b<8 or b>=16:
        print('   top3 candidates:',[(round(c[0],2),c[1],c[2],round(c[3],3)) for c in cand_stats[:3]])
    if b in (0,8,16):
        print('   coeffs:')
        for s in range(8): print('    s',s,allsnap[s],'float',[round(v,3) for v in allfloat[s]],'rms',round(rmslist[s],2))
json.dump({str(k):{kk:(vv if not isinstance(vv,np.ndarray) else vv.tolist()) for kk,vv in v.items()} for k,v in results.items()},open('scratch/61/banks_parsed.json','w'),indent=1)
