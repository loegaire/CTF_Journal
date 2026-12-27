import wave, numpy as np
from scipy.signal import stft
from PIL import Image
wavs=['wavs/Transmission_01.wav','wavs/Transmission_02.wav','wavs/Transmission_03.wav']
sig=[]
for w in wavs:
    wf=wave.open(w,'rb'); n=wf.getnframes(); sr=wf.getframerate()
    sig.append(np.frombuffer(wf.readframes(n),dtype='<i2').astype(np.float32)/32768.0)
x=np.concatenate(sig)
f,t,Z=stft(x,fs=sr,nperseg=1024,noverlap=1024-64)
S=np.abs(Z)
def render(a,b,f0,f1,fn,width=1600,height=700,topdb=16):
    it0=np.searchsorted(t,a); it1=np.searchsorted(t,b)
    if0=np.searchsorted(f,f0); if1=np.searchsorted(f,f1)
    M=S[if0:if1,it0:it1]
    dB=20*np.log10(M+1e-9)
    mx=dB.max()
    v=np.clip(1-(mx-dB)/topdb,0,1)
    im=Image.fromarray((v[::-1]*255).astype(np.uint8)).resize((width,height),Image.LANCZOS)
    im.save(fn)
    print(fn,'t',a,b,'f',round(f[if0]),round(f[if1-1]))
for i,(a,b) in enumerate([(0,9.8),(9.8,19.6),(19.6,29.2)]):
    render(a,b,5400,8200,f'work2/TL{i}.png')
for i,(a,b) in enumerate([(0,9.8),(9.8,19.6),(19.6,29.2)]):
    render(a,b,2300,5000,f'work2/BL{i}.png')
