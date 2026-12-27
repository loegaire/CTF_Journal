import numpy as np, wave, sys
from PIL import Image, ImageFilter

DIR='/home/thinh/ctf/bypassctf/scratch/56/wavs'
def load(i):
    w=wave.open(f'{DIR}/Transmission_0{i}.wav','rb')
    return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)

def stft(x, nfft, hop):
    w=np.hanning(nfft).astype(np.float64)
    frames=np.lib.stride_tricks.sliding_window_view(x,nfft)[::hop]
    S=np.abs(np.fft.rfft(frames*w,axis=1))
    return S

def render(x, sr=24000, nfft=1024, hop=32, f0=5500, f1=8500, out='/tmp/r.png',
           bgq=50, topdb=14.0, gamma=0.6, tmed=1, fmed=1, invert=False, rowscale=1.0):
    S=stft(x,nfft,hop)
    freqs=np.fft.rfftfreq(nfft,1/sr)
    m=(freqs>=f0)&(freqs<=f1)
    D=20*np.log10(S[:,m]+1e-6)
    bg=np.percentile(D,bgq,axis=0)
    A=D-bg
    A=np.clip(A,0,topdb)/topdb
    if tmed>1 or fmed>1:
        # simple box filter
        from scipy.ndimage import uniform_filter
        A=uniform_filter(A,size=(tmed,fmed),mode='nearest')
    A=np.clip(A,0,1)**gamma
    if invert: A=1-A
    img=(A.T[::-1]*255).astype(np.uint8)
    im=Image.fromarray(img)
    if rowscale!=1.0:
        im=im.resize((im.width, int(im.height*rowscale)), Image.LANCZOS)
    im.save(out)
    print(out, im.size, 'bg range', float(bg.min()), float(bg.max()))

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('order',help='e.g. 123 or 1 or 12')
    ap.add_argument('--nfft',type=int,default=1024)
    ap.add_argument('--hop',type=int,default=32)
    ap.add_argument('--f0',type=float,default=5500)
    ap.add_argument('--f1',type=float,default=8500)
    ap.add_argument('--out',default='/tmp/r.png')
    ap.add_argument('--topdb',type=float,default=14.0)
    ap.add_argument('--gamma',type=float,default=0.6)
    ap.add_argument('--bgq',type=float,default=50)
    ap.add_argument('--tmed',type=int,default=1)
    ap.add_argument('--fmed',type=int,default=1)
    ap.add_argument('--rowscale',type=float,default=1.0)
    ap.add_argument('--invert',action='store_true')
    a=ap.parse_args()
    xs=[load(int(c)) for c in a.order]
    x=np.concatenate(xs)
    render(x,nfft=a.nfft,hop=a.hop,f0=a.f0,f1=a.f1,out=a.out,bgq=a.bgq,
           topdb=a.topdb,gamma=a.gamma,tmed=a.tmed,fmed=a.fmed,invert=a.invert,rowscale=a.rowscale)
