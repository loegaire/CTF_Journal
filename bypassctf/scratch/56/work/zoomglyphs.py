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
def tile(lab,A,a,b,path,H=260,W=760):
    c=A[2*a:2*b].T[::-1]
    im=Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).resize((W,H),Image.LANCZOS)
    out=Image.new('L',(W,H+22),30); out.paste(im,(0,22)); ImageDraw.Draw(out).text((4,4),lab,fill=255)
    out.save(path); print(path)
tile('T10 6173-6831',top,6173,6831,'z_T10.png')
tile('T15 9477-10130',top,9477,10130,'z_T15.png')
tile('T11 6831-7468',top,6831,7468,'z_T11.png')
tile('B6 3500-4200',bot,3500,4200,'z_B6.png')
tile('B7 4200-4855',bot,4200,4855,'z_B7.png')
tile('T7 4191-4833',top,4191,4833,'z_T7.png')
tile('T9 5543-6173',top,5543,6173,'z_T9.png')
tile('T8 4833-5543',top,4833,5543,'z_T8.png')
tile('T12 7468-8129',top,7468,8129,'z_T12.png')
