import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
L = x[:,0].astype(float); R = x[:,1].astype(float); M=(L+R)/2; S=(L-R)/2
print("corr L,R:", np.corrcoef(L,R)[0,1], "corr M,S:", np.corrcoef(M,S)[0,1])
print("std L,R,M,S:", L.std(), R.std(), M.std(), S.std())
# cross-correlation at small lags
for lag in range(-5,6):
    if lag>=0: c = np.corrcoef(L[:len(L)-lag], R[lag:])[0,1]
    else: c = np.corrcoef(L[-lag:], R[:len(R)+lag])[0,1]
    print("lag",lag,"corr",round(c,4))
# spectrum of S vs M in 0-4000
from scipy import signal
for nm,sig in [("M",M),("S",S)]:
    f,P = signal.welch(sig, fs=sr, nperseg=4096)
    top = np.argsort(P)[-10:][::-1]
    print(nm, "top freqs:", [(round(float(f[i]),1), round(float(P[i]),1)) for i in top])
# check fine structure at start using STFT 100 samples hop 20
LOW = [679.7, 751.0, 830.8, 917.9]; HIGH=[1181.0,1303.1,1442.2,1592.3]
N=len(M)
win=100
print("\nstart fine decode (win100, hop20), class=li*4+hi, and rms:")
for st in range(0, 1500, 20):
    seg = M[st:st+win]
    if len(seg)<win: break
    ps=[abs(np.dot(seg*np.hanning(win), np.exp(-2j*np.pi*(f/sr)*np.arange(win))))**2 for f in LOW+HIGH]
    li=int(np.argmax(ps[:4])); hi=int(np.argmax(ps[4:]))
    conf=(ps[li]+ps[4+hi])/(sum(ps)+1e-9)
    print(f"{st:5d} rms={np.sqrt(np.mean(seg**2)):7.0f} class={(li*4+hi):X} conf={conf:.2f}")
