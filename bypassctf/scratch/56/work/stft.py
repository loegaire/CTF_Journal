import numpy as np, wave, sys
from PIL import Image

def load(i):
    w=wave.open(f'/home/thinh/ctf/bypassctf/scratch/56/wavs/Transmission_0{i}.wav','rb')
    return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)

def stft(x, nfft=2048, hop=64, win='hann'):
    w=np.hanning(nfft)
    frames=np.lib.stride_tricks.sliding_window_view(x,nfft)[::hop]
    S=np.abs(np.fft.rfft(frames*w,axis=1))
    return S

def render(S, sr=24000, nfft=2048, f0=0, f1=12000, hop=64, out='/tmp/x.png', vlo=60, vhi=99.8, invert=False, gain=1.0):
    freqs=np.fft.rfftfreq(nfft,1/sr)
    m=(freqs>=f0)&(freqs<=f1)
    B=S[:,m]
    # dB
    D=20*np.log10(B+1e-9)
    lo=np.percentile(D,vlo); hi=np.percentile(D,vhi)
    D=np.clip((D-lo)/(hi-lo),0,1)
    D=(D**gain)
    if invert: D=1-D
    img=(D.T[::-1]*255).astype(np.uint8)  # freq axis up
    Image.fromarray(img).save(out)
    print(out, img.shape, 'range', lo, hi)

if __name__=='__main__':
    i=int(sys.argv[1]); nfft=int(sys.argv[2]); hop=int(sys.argv[3])
    f0=float(sys.argv[4]); f1=float(sys.argv[5]); out=sys.argv[6]
    vlo=float(sys.argv[7]) if len(sys.argv)>7 else 60
    vhi=float(sys.argv[8]) if len(sys.argv)>8 else 99.8
    x=load(i); S=stft(x,nfft,hop); render(S,24000,nfft,f0,f1,hop,out,vlo,vhi)
