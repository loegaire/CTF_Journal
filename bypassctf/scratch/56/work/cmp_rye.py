import numpy as np, sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/56/work')
from ruler import load
from PIL import Image, ImageDraw, ImageFont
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
top=band(x,2048,32,5480,8100)
obs=top[2*176:2*4191].T[::-1]   # (F, T)  high freq top
print(obs.shape)
# crop ink bbox rows
m=obs>0.3
ys,xs=np.nonzero(m)
o=obs[ys.min():ys.max()+1, xs.min():xs.max()+1]
print('bbox',o.shape)
H=120; W=1600
oimg=Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).resize((W,H), Image.LANCZOS)
# font render
txt='BYPASS'
f=ImageFont.truetype('fonts/rye/rye-v17-latin-regular.ttf', 200)
im=Image.new('L',(2000,400),0); d=ImageDraw.Draw(im); d.text((20,20), txt, font=f, fill=255)
a=np.asarray(im); ys,xs=np.nonzero(a>60)
c=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)).resize((W,H), Image.LANCZOS)
out=Image.new('L',(W,H*2+30),30)
out.paste(oimg,(0,10)); out.paste(c,(0,H+20))
out.save('cmp_rye_BYPASS.png')
print('saved')
