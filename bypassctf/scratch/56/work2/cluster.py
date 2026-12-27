import wave, numpy as np
from scipy.signal import stft
from PIL import Image

wavs=['wavs/Transmission_01.wav','wavs/Transmission_02.wav','wavs/Transmission_03.wav']
sig=[]
for w in wavs:
    wf=wave.open(w,'rb'); n=wf.getnframes(); sr=wf.getframerate()
    sig.append(np.frombuffer(wf.readframes(n),dtype='<i2').astype(np.float32)/32768.0)
x=np.concatenate(sig)
f,t,Z=stft(x,fs=sr,nperseg=1024,noverlap=1024-32)
S=np.abs(Z)
DB=20*np.log10(S+1e-9)

def cut(a,b,f0,f1,W=64,H=48,topdb=18):
    it0=np.searchsorted(t,a); it1=np.searchsorted(t,b)
    if0=np.searchsorted(f,f0); if1=np.searchsorted(f,f1)
    D=DB[if0:if1,it0:it1]
    mx=np.percentile(D,99.8)
    A=np.clip((D-(mx-topdb))/topdb,0,1)
    return np.asarray(Image.fromarray((A[::-1]*400).astype(np.uint8)).resize((W,H),Image.BILINEAR),dtype=np.float32)/255.0

# positions
TOP0,PTO=0.49,1.7825; BOT0,PBO=0.82,1.768
names=[]; mats=[]
for i in range(16):
    a=TOP0+PTO*i; names.append(f'T{i+1}'); mats.append(cut(a,a+PTO,5360,8220))
for i in range(11):
    a=BOT0+PBO*i; names.append(f'B{i+1}'); mats.append(cut(a,a+PBO,2300,5000))
M=np.array(mats)
N=len(M)
def nc(a,b):
    a=a-a.mean(); b=b-b.mean()
    return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-9))
def sim(A,B):
    best=-1
    for dx in range(-3,4):
        for dy in range(-2,3):
            Bs=np.roll(np.roll(B,dy,0),dx,1)
            v=nc(A,Bs)
            if v>best: best=v
    return best
S2=np.zeros((N,N))
for i in range(N):
    for j in range(i+1,N):
        S2[i,j]=S2[j,i]=sim(M[i],M[j])
np.save('work2/sim27.npy',S2)
for i in range(N):
    top=np.argsort(-S2[i])[:4]
    print(names[i], ' '.join(f'{names[j]}:{S2[i,j]:.2f}' for j in top if S2[i,j]>0.3))
