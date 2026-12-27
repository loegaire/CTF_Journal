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
    A=uniform_filter(A,(3,3),mode='nearest')
    return A,f[m]
x=np.concatenate([load(i) for i in '123'])
TOPB=[('T1',176,872),('T2',872,1217),('T3',1217,2154),('T4',2154,2835),('T5',2835,3516),('T6',3516,4191),
 ('T7',4191,4833),('T8',4833,5543),('T9',5543,6173),('T10',6173,6831),('T11',6831,7468),('T12',7468,8129),
 ('T13',8129,8816),('T14',8796,9477),('T15',9477,10130),('T16',10130,10866)]
BOTB=[('B1',180,860),('B2',790,1490),('B3',1480,2190),('B4',2150,2890),('B5',2800,3520),('B6',3500,4200),
 ('B7',4200,4855),('B8',4855,5497),('B9',5498,6208),('B10',6207,6837),('B11',6837,7489)]
top,ft=band(x,2048,32,5480,8100)
bot,fb=band(x,2048,32,2330,4950)
print('top band freq range',ft[0],ft[-1],'nbins',len(ft))
print('bot band freq range',fb[0],fb[-1],'nbins',len(fb))
def rep(name, A, f, boxes, hzper):
    for lab,a,b in boxes:
        c=A[2*a:2*b].T  # (F,T) freq increasing
        m=c>0.35
        ys,xs=np.nonzero(m)
        if len(xs)<10: print(lab,'empty'); continue
        f0=f[ys.min()]; f1=f[ys.max()]
        print(f'{lab}: tcols={b-a} bboxfreq {f0:.0f}-{f1:.0f} height={f1-f0:.0f} Hz  rows={ys.max()-ys.min()+1}')
rep('top',top,ft,TOPB,0)
rep('bot',bot,fb,BOTB,0)
