import sys, wave, numpy as np
from scipy.signal import stft
wavs=['wavs/Transmission_01.wav','wavs/Transmission_02.wav','wavs/Transmission_03.wav']
sig=[]
for w in wavs:
    wf=wave.open(w,'rb')
    n=wf.getnframes(); sr=wf.getframerate()
    d=np.frombuffer(wf.readframes(n),dtype='<i2').astype(np.float32)/32768.0
    sig.append(d)
x=np.concatenate(sig)
print('sr',sr,'len',len(x),'dur',len(x)/sr)
f,t,Z=stft(x,fs=sr,nperseg=1024,noverlap=1024-64)
S=np.abs(Z)
# top band 5480-8100
def band(a,b):
    m=(f>=a)&(f<=b)
    return S[m].mean(axis=0)
top=band(5480,8100); bot=band(2330,4950)
for name,e in (('top',top),('bot',bot)):
    # smooth
    k=np.ones(5)/5
    es=np.convolve(e,k,'same')
    thr=es.max()*0.15
    on=es>thr
    # find runs
    d=np.diff(on.astype(int)); st=np.where(d==1)[0]+1; en=np.where(d==-1)[0]+1
    if on[0]: st=np.r_[0,st]
    if on[-1]: en=np.r_[en,len(on)]
    runs=[(t[a],t[b-1]) for a,b in zip(st,en) if t[b-1]-t[a]>0.15]
    print(name,'runs',len(runs))
    for i,(a,b) in enumerate(runs):
        print(f'  {i:2d} {a:6.3f} - {b:6.3f}  len {b-a:.3f}  gap {a-runs[i-1][1] if i else a:.3f}')
np.save('work2/top_env.npy',top); np.save('work2/bot_env.npy',bot)
