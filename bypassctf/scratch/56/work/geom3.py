import numpy as np, sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/56/work')
from ruler import load
from scipy.ndimage import uniform_filter
def band(x,nfft,hop,f0,f1,topdb=12,bgq=50):
    w=np.hanning(nfft)
    fr=np.lib.stride_tricks.sliding_window_view(x,nfft)[::hop]
    S=np.abs(np.fft.rfft(fr*w,axis=1))
    f=np.fft.rfftfreq(nfft,1/24000)
    m=(f>=f0)&(f<=f1)
    D=20*np.log10(S[:,m]+1e-6)
    bg=np.percentile(D,bgq,axis=0)
    A=np.clip(D-bg,0,topdb)/topdb
    return uniform_filter(A,(3,3),mode='nearest'), f[m]
x=np.concatenate([load(i) for i in '123'])
top,ft=band(x,2048,32,5480,8100)
bot,fb=band(x,2048,32,2330,4950)
TOPB=[('T1',176,872),('T2',872,1217),('T3',1217,2154),('T4',2154,2835),('T5',2835,3516),('T6',3516,4191),
 ('T7',4191,4833),('T8',4833,5543),('T9',5543,6173),('T10',6173,6831),('T11',6831,7468),('T12',7468,8129),
 ('T13',8129,8816),('T14',8796,9477),('T15',9477,10130),('T16',10130,10866)]
BOTB=[('B1',180,860),('B2',790,1490),('B3',1480,2190),('B4',2150,2890),('B5',2800,3520),('B6',3500,4200),
 ('B7',4200,4855),('B8',4855,5497),('B9',5498,6208),('B10',6207,6837),('B11',6837,7489)]
def stats(A,f,boxes,tag):
    print('==',tag)
    for lab,a,b in boxes:
        c=A[2*a:2*b].T  # (F,T)
        # per-row ink mass above threshold
        m=c>0.5
        rows=m.sum(axis=1).astype(float)
        if rows.sum()<10: print(lab,'empty'); continue
        p=rows/rows.sum()
        cs=np.cumsum(p)
        lo=f[np.searchsorted(cs,0.03)]; hi=f[np.searchsorted(cs,0.97)]
        mean=(p*f).sum()
        # peak row
        pk=f[np.argmax(rows)]
        print(f'{lab}: 3-97% {lo:.0f}-{hi:.0f} (h={hi-lo:.0f}) mean={mean:.0f} peak={pk:.0f} ink={m.sum()}')
stats(top,ft,TOPB,'TOP'); stats(bot,fb,BOTB,'BOT')
