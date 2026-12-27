import numpy as np, sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/56/work')
from ruler import load
from PIL import Image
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
    return uniform_filter(A,(3,3),mode='nearest')
def norm_mask(arr, thr=0.3, GW=64, GH=64):
    b=(arr>thr)
    ys,xs=np.nonzero(b)
    if len(xs)<20: return None
    sub=b[ys.min():ys.max()+1, xs.min():xs.max()+1]
    im=Image.fromarray((sub*255).astype(np.uint8)).resize((GW,GH), Image.BILINEAR)
    return (np.asarray(im)>100).astype(np.float64)
def corr(a,b):
    a=a-a.mean(); b=b-b.mean()
    return float((a*b).sum()/(np.sqrt((a*a).sum()*(b*b).sum())+1e-9))
x=np.concatenate([load(i) for i in '123'])
top=band(x,2048,32,5480,8100); bot=band(x,2048,32,2330,4950)
TOP=[('T1',176,872),('T2',872,1217),('T3',1217,2154),('T4',2154,2835),('T5',2835,3516),('T6',3516,4191),
 ('T7',4191,4833),('T8',4833,5543),('T9',5543,6173),('T10',6173,6831),('T11',6831,7468),('T12',7468,8129),
 ('T13',8129,8816),('T14',8796,9477),('T15',9477,10130),('T16',10130,10866)]
BOT=[('B1',180,860),('B2',790,1490),('B3',1480,2190),('B4',2150,2890),('B5',2800,3520),('B6',3500,4200),
 ('B7',4200,4855),('B8',4855,5497),('B9',5498,6208),('B10',6207,6837),('B11',6837,7489)]
labs=[]; M=[]
for lab,a,b in TOP:
    m=norm_mask(top[2*a:2*b].T[::-1]); labs.append(lab); M.append(m)
for lab,a,b in BOT:
    m=norm_mask(bot[2*a:2*b].T[::-1]); labs.append(lab); M.append(m)
n=len(labs)
C=np.zeros((n,n))
for i in range(n):
    for j in range(n):
        C[i,j]=corr(M[i],M[j])
print('     '+' '.join(f'{l:>4}' for l in labs))
for i,l in enumerate(labs):
    print(f'{l:>4} '+' '.join(f'{C[i,j]:4.2f}' for j in range(n)))
# best partner and >0.7 list
for i,l in enumerate(labs):
    hi=[(round(C[i,j],2),labs[j]) for j in range(n) if j!=i and C[i,j]>0.65]
    hi.sort(reverse=True)
    print(l,'->',hi)
