import numpy as np, sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/56/work')
from ruler import load, band
from scipy.signal import correlate2d

def get_img(order, f0, f1, nfft=1024, hop=64):
    xs=[load(int(c)) for c in order]
    return band(np.concatenate(xs),nfft=nfft,hop=hop,f0=f0,f1=f1,topdb=12)

def norm(a):
    a=a-a.mean()
    s=np.sqrt((a**2).sum())
    return a/(s+1e-9)

def match(Timg, Bimg, x0, x1, yshifts=range(-6,7)):
    T=Timg[:, x0:x1]
    best=None
    for ys in yshifts:
        if ys>=0:
            B=Bimg[ys:ys+T.shape[0],:]
        else:
            B=Bimg[:T.shape[0]+ys,:]
        if B.shape[0]<T.shape[0]: continue
        Bn=(B-B.mean(axis=0,keepdims=True))
        # normalize each column window by its own norm via sliding sums
        # slide over B width
        nw=T.shape[1]
        if B.shape[1]<nw: continue
        # use correlate2d with T normalized
        Tn=T-T.mean()
        c=correlate2d(B,Tn,mode='valid')[0]  # (W-nw+1,)
        # norm of sliding window
        Bb=B
        win=((Bb**2).sum(axis=0))
        csum=np.cumsum(np.concatenate([[0],win]))
        norms=np.sqrt(np.maximum(csum[nw:]-csum[:-nw],1e-9))
        sc=c/norms
        if best is None: best=(sc,ys)
        else:
            m=sc.max()
            if m>best[0].max(): best=(sc,ys)
    return best

if __name__=='__main__':
    top=get_img('123',5480,8100)
    bot=get_img('12',2330,4950)
    print('top',top.shape,'bot',bot.shape)
    # S template: top glyph 2600..3500
    for label,(a,b) in [('S1',(2600,3500)),('S2',(3500,4350)),('E?',(4350,4750)),('B',(180,850))]:
        sc,ys=match(top,bot,a,b)
        # top peaks
        idx=np.argsort(sc)[::-1]
        # non-max suppress
        picked=[]
        for i in idx:
            xi=int(i)
            if all(abs(xi-p)>200 for p in picked):
                picked.append(xi)
            if len(picked)>=6: break
        print(label,(a,b),'yshift',ys,'peaks:',[(p,round(float(sc[p]),3)) for p in picked])
