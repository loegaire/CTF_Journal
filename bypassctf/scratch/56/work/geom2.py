import numpy as np, sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/56/work')
from geom import band, load, TOPB, BOTB
x=np.concatenate([load(i) for i in '123'])
top,ft=band(x,2048,32,5480,8100)
bot,fb=band(x,2048,32,2330,4950)
def rep(A,f,boxes,tag):
    print('==',tag)
    for lab,a,b in boxes:
        c=A[2*a:2*b].T  # (F,T)
        rp=c.mean(axis=1)
        # smooth
        k=np.ones(3)/3; rps=np.convolve(rp,k,'same')
        thr=rps.max()*0.45
        ys=np.nonzero(rps>thr)[0]
        if len(ys)==0: print(lab,'none'); continue
        # also column profile
        cp=c.mean(axis=0); cps=np.convolve(cp,k,'same')
        xs=np.nonzero(cps>cps.max()*0.45)[0]
        print(f'{lab}: freq {f[ys.min()]:.0f}-{f[ys.max()]:.0f} Hz ({f[ys.max()]-f[ys.min()]:.0f} Hz)  rows {ys.min()}-{ys.max()}; cols {xs.min()}-{xs.max()} of {c.shape[1]}')
rep(top,ft,TOPB,'TOP')
rep(bot,fb,BOTB,'BOT')
