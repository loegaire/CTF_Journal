import wave, numpy as np
from scipy.signal import stft
from scipy.ndimage import uniform_filter
from PIL import Image

wavs=['wavs/Transmission_01.wav','wavs/Transmission_02.wav','wavs/Transmission_03.wav']
sig=[]
for w in wavs:
    wf=wave.open(w,'rb'); n=wf.getnframes(); sr=wf.getframerate()
    sig.append(np.frombuffer(wf.readframes(n),dtype='<i2').astype(np.float32)/32768.0)
x=np.concatenate(sig)
f,t,Z=stft(x,fs=sr,nperseg=1024,noverlap=1024-32)
S=np.abs(Z)

def otsu(D):
    hist,edges=np.histogram(D,bins=256)
    hist=hist.astype(float); p=hist/hist.sum()
    c=(edges[:-1]+edges[1:])/2
    w0=np.cumsum(p); w1=1-w0
    m0=np.cumsum(p*c)/np.maximum(w0,1e-9); m1=(np.sum(p*c)-np.cumsum(p*c))/np.maximum(w1,1e-9)
    v=w0*w1*(m0-m1)**2
    return c[np.nanargmax(v)]

def get_mask(a,b,f0,f1,thr_off=0.0):
    it0=np.searchsorted(t,a); it1=np.searchsorted(t,b)
    if0=np.searchsorted(f,f0); if1=np.searchsorted(f,f1)
    D=20*np.log10(S[if0:if1,it0:it1]+1e-9)
    Ds=uniform_filter(D,(3,3),mode='nearest')
    th=otsu(Ds)+thr_off
    m=Ds>th
    ys,xs=np.nonzero(m)
    if len(xs)<30: return None
    sub=m[ys.min():ys.max()+1, xs.min():xs.max()+1]
    return sub

BT,TP=5400,8200; BB,BP=2300,5000
GL={
 'T1B':(0.50,2.26,BT,TP),
 'T3P':(4.06,5.78,BT,TP),
 'T4A':(5.79,7.55,BT,TP),
 'T5S':(7.60,9.38,BT,TP),
 'T9E':(14.95,16.50,BT,TP),
 'T10c1':(16.66,18.25,BT,TP),
 'T12U':(19.95,21.65,BT,TP),
 'T16G6':(27.08,28.82,BT,TP),
 'B7G13':(11.16,12.88,BB,BP),
 'B8G5':(12.88,14.66,BB,BP),
 'B9G6':(14.68,16.44,BB,BP),
 'B1E':(0.80,2.30,BB,BP),
}
out={}
for k,(a,b,f0,f1) in GL.items():
    sub=get_mask(a,b,f0,f1)
    if sub is None: print(k,'EMPTY'); continue
    out[k]=sub
    img=(sub[::-1]*255).astype(np.uint8)  # flip so high freq at top
    Image.fromarray(img).resize((sub.shape[1]*2, sub.shape[0]*3), Image.NEAREST).save(f'work2/m_{k}.png')
    print(k,'bbox',sub.shape,'ink',round(float(sub.mean()),3))
np.savez('work2/binary_masks.npz', **out)
