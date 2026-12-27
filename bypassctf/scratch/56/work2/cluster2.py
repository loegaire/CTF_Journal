import wave, numpy as np
from scipy.signal import stft
from PIL import Image
from scipy.ndimage import median_filter

wavs=['wavs/Transmission_01.wav','wavs/Transmission_02.wav','wavs/Transmission_03.wav']
sig=[]
for w in wavs:
    wf=wave.open(w,'rb'); n=wf.getnframes(); sr=wf.getframerate()
    sig.append(np.frombuffer(wf.readframes(n),dtype='<i2').astype(np.float32)/32768.0)
x=np.concatenate(sig)
f,t,Z=stft(x,fs=sr,nperseg=1024,noverlap=1024-32)
S=np.abs(Z); DB=20*np.log10(S+1e-9)

def glyph_img(a,b,f0,f1,W=64,H=48,topdb=15):
    it0=np.searchsorted(t,a); it1=np.searchsorted(t,b)
    if0=np.searchsorted(f,f0); if1=np.searchsorted(f,f1)
    D=DB[if0:if1,it0:it1]
    D=median_filter(D,size=(3,3))
    mx=np.percentile(D,99.8)
    A=np.clip((D-(mx-topdb))/topdb,0,1)
    m=A>0.25
    ys,xs=np.nonzero(m)
    if len(xs)<30: return None
    sub=A[ys.min():ys.max()+1, xs.min():xs.max()+1]
    return np.asarray(Image.fromarray((sub[::-1]*255).astype(np.uint8)).resize((W,H),Image.BILINEAR),dtype=np.float32)/255.0

TOP0,PTO=0.49,1.778
BOT0,PBO=0.72,1.75
names=[]; mats=[]
for i in range(16):
    a=TOP0+PTO*i
    g=glyph_img(a,a+PTO,5500,8100)
    names.append(f'T{i+1}'); mats.append(g)
for i in range(11):
    a=BOT0+PBO*i
    g=glyph_img(a,a+PBO,2300,5000)
    names.append(f'B{i+1}'); mats.append(g)
print('missing:',[n for n,g in zip(names,mats) if g is None])
M=[g for g in mats if g is not None]
N=len(M)
def nc(a,b):
    a=a-a.mean(); b=b-b.mean()
    return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-9))
def sim(A,B,R=2):
    best=-1
    for dx in range(-R,R+1):
        for dy in range(-R,R+1):
            v=nc(A,np.roll(np.roll(B,dy,0),dx,1))
            if v>best: best=v
    return best
S2=np.zeros((N,N))
for i in range(N):
    for j in range(i+1,N):
        S2[i,j]=S2[j,i]=sim(M[i],M[j])
np.save('work2/sim27b.npy',S2)
for i in range(N):
    order=np.argsort(-S2[i])[:3]
    print(names[i], ' '.join(f'{names[j]}:{S2[i,j]:.2f}' for j in order))
# cluster
import scipy.cluster.hierarchy as sch
Z=sch.linkage(1-S2[np.triu_indices(N,1)],'average')
cl=sch.fcluster(Z,0.5,'distance')
print('clusters:', cl)
