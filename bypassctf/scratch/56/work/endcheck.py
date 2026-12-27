import numpy as np, sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/56/work')
from ruler import load
from PIL import Image
from scipy.ndimage import uniform_filter
def spec(x,nfft=1024,hop=32,topdb=12):
    w=np.hanning(nfft)
    fr=np.lib.stride_tricks.sliding_window_view(x,nfft)[::hop]
    S=np.abs(np.fft.rfft(fr*w,axis=1))
    D=20*np.log10(S+1e-6)
    bg=np.percentile(D,50,axis=0)
    A=np.clip(D-bg,0,topdb)/topdb
    return uniform_filter(A,(3,3),mode='nearest')
x=load(3)
# last 1 s
n=24000
seg=x[-n:]
A=spec(seg,1024,32)
img=(np.clip(A,0,1).T[::-1]*255).astype(np.uint8)
im=Image.fromarray(img).resize((1800, 900), Image.LANCZOS)
im.save('f3_last1s_full.png')
# also check first 0.5 s of F3 and last 0.5s of F2 for anything
for i in (1,2,3):
    xx=load(i)
    A1=spec(xx[:12000],1024,32); Image.fromarray((np.clip(A1,0,1).T[::-1]*255).astype(np.uint8)).resize((1800,900),Image.LANCZOS).save(f'f{i}_first05s.png')
    A2=spec(xx[-12000:],1024,32); Image.fromarray((np.clip(A2,0,1).T[::-1]*255).astype(np.uint8)).resize((1800,900),Image.LANCZOS).save(f'f{i}_last05s.png')
print('ok')
