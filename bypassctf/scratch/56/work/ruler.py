import numpy as np, wave, sys
from PIL import Image, ImageDraw
from scipy.ndimage import uniform_filter

DIR='/home/thinh/ctf/bypassctf/scratch/56/wavs'
def load(i):
    w=wave.open(f'{DIR}/Transmission_0{i}.wav','rb')
    return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)

def band(x,nfft=1024,hop=64,f0=5500,f1=8500,topdb=12,bgq=50):
    w=np.hanning(nfft)
    fr=np.lib.stride_tricks.sliding_window_view(x,nfft)[::hop]
    S=np.abs(np.fft.rfft(fr*w,axis=1))
    f=np.fft.rfftfreq(nfft,1/24000)
    m=(f>=f0)&(f<=f1)
    D=20*np.log10(S[:,m]+1e-6)
    bg=np.percentile(D,bgq,axis=0)
    A=np.clip(D-bg,0,topdb)/topdb
    A=uniform_filter(A,(3,3),mode='nearest')
    return A

def save_ruler(A, prefix, chunk=1820, rowscale=2.0, tick=250, label=500):
    img=(np.clip(A,0,1).T[::-1]*255).astype(np.uint8)
    im=Image.fromarray(img)
    if rowscale!=1.0:
        im=im.resize((im.width,int(im.height*rowscale)),Image.LANCZOS)
    W,H=im.size
    out=Image.new('L',(W,H+30),40)
    out.paste(im,(0,30))
    d=ImageDraw.Draw(out)
    for x in range(0,W,tick):
        d.line([(x,20),(x,30)],fill=255)
        if x%label==0:
            d.text((x+3,2),str(x),fill=255)
    nchunks=(W+chunk-1)//chunk
    for i in range(nchunks):
        c=out.crop((i*chunk,0,min(W,(i+1)*chunk),out.height))
        c.save(f'{prefix}_r{i}.png')
        print(f'{prefix}_r{i}.png', c.size, 'xrange', i*chunk, min(W,(i+1)*chunk))

if __name__=='__main__':
    order=sys.argv[1]; f0=float(sys.argv[2]); f1=float(sys.argv[3]); prefix=sys.argv[4]
    xs=[load(int(c)) for c in order]
    A=band(np.concatenate(xs),f0=f0,f1=f1)
    save_ruler(A,prefix)
