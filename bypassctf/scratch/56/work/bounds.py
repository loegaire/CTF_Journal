import numpy as np, sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/56/work')
from ruler import load
from PIL import Image, ImageDraw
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
x=np.concatenate([load(i) for i in '123'])
top=band(x,2048,32,5480,8100); bot=band(x,2048,32,2330,4950)
TB=[('T1',176,872),('T2',872,1217),('T3',1217,2154),('T4',2154,2835),('T5',2835,3516),('T6',3516,4191),('T7',4191,4833),('T8',4833,5543),('T9',5543,6173),('T10',6173,6831),('T11',6831,7468),('T12',7468,8129),('T13',8129,8816),('T14',8796,9477),('T15',9477,10130),('T16',10130,10866)]
BB=[('B1',180,860),('B2',790,1490),('B3',1480,2190),('B4',2150,2890),('B5',2800,3520),('B6',3500,4200),('B7',4200,4855),('B8',4855,5497),('B9',5498,6208),('B10',6207,6837),('B11',6837,7489)]
def render(A,boxes,pref,x0=0,x1=None):
    if x1 is None: x1=A.shape[0]//2
    c=A[2*x0:2*x1].T[::-1]
    im=Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8))
    im=im.resize((1800, 380), Image.LANCZOS).convert('RGB')
    d=ImageDraw.Draw(im)
    W=im.width
    for lab,a,b in boxes:
        if b<=x0 or a>=x1: continue
        px=(2*a-2*x0)/(2*x1-2*x0)*W
        d.line([(px,0),(px,im.height)], fill=(255,0,0), width=2)
        d.text((px+3,3), lab, fill=(0,255,0))
    im.save(pref)
    print(pref)
render(top,TB,'bounds_top_a.png',0,5600)
render(top,TB,'bounds_top_b.png',5600,10931)
render(bot,BB,'bounds_bot_a.png',0,5600)
render(bot,BB,'bounds_bot_b.png',5600,7600)
