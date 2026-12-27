import wave, numpy as np
from scipy.signal import stft
from scipy.ndimage import median_filter
from PIL import Image

wavs=['wavs/Transmission_01.wav','wavs/Transmission_02.wav','wavs/Transmission_03.wav']
sig=[]
for w in wavs:
    wf=wave.open(w,'rb'); n=wf.getnframes(); sr=wf.getframerate()
    sig.append(np.frombuffer(wf.readframes(n),dtype='<i2').astype(np.float32)/32768.0)
x=np.concatenate(sig)
f,t,Z=stft(x,fs=sr,nperseg=1024,noverlap=1024-32)
S=np.abs(Z)
with np.errstate(divide='ignore'):
    DB=20*np.log10(S+1e-9)

def get_mask(a,b,f0,f1,topdb=12):
    it0=np.searchsorted(t,a); it1=np.searchsorted(t,b)
    if0=np.searchsorted(f,f0); if1=np.searchsorted(f,f1)
    D=DB[if0:if1,it0:it1]
    D=median_filter(D,size=(3,3))
    mx=np.percentile(D,99.8)
    m=D>mx-topdb
    ys,xs=np.nonzero(m)
    if len(xs)<30: return None
    return m[ys.min():ys.max()+1, xs.min():xs.max()+1]

BT,TP=5380,8220; BB,BP=2300,5000
GL={
 'T1B':(0.50,2.26,BT,TP),'T3P':(4.06,5.78,BT,TP),'T4A':(5.79,7.55,BT,TP),
 'T5S':(7.60,9.38,BT,TP),'T9E':(14.95,16.50,BT,TP),'T10c1':(16.66,18.25,BT,TP),
 'T12U':(19.95,21.65,BT,TP),'T16G6':(27.08,28.82,BT,TP),'T15G11':(25.30,27.05,BT,TP),
 'T11G9':(18.25,19.95,BT,TP),'T7G5':(11.16,12.90,BT,TP),
 'B7G13':(11.16,12.88,BB,BP),'B8G5':(12.88,14.66,BB,BP),'B9G6':(14.68,16.44,BB,BP),
 'B1E':(0.80,2.30,BB,BP),
}
out={}
for k,(a,b,f0,f1) in GL.items():
    sub=get_mask(a,b,f0,f1)
    if sub is None: print(k,'EMPTY'); continue
    out[k]=sub
    Image.fromarray((sub[::-1]*255).astype(np.uint8)).save(f'work2/c_{k}.png')
    print(k, sub.shape, round(float(sub.mean()),3))
np.savez('work2/masks3.npz', **out)
