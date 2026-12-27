import wave, struct, json, math
import numpy as np

def load_wav(path):
    w=wave.open(path,'rb'); n=w.getnframes(); nch=w.getnchannels(); rate=w.getframerate(); sw=w.getsampwidth()
    raw=w.readframes(n); w.close()
    a=np.frombuffer(raw,dtype='<i2').astype(np.float64).reshape(-1,nch)
    return rate, a

rate, pilot = load_wav('/home/thinh/ctf/bypassctf/scratch/21/pilot.wav')
D = pilot[:,0]-pilot[:,1]
mx=np.max(np.abs(D))
print("pilot n",len(D),"max",mx)
# find bursts with threshold 1% and 5%
for frac in [0.01,0.05,0.1]:
    thr=mx*frac
    nz=np.where(np.abs(D)>thr)[0]
    # split into contiguous groups with gap > 20
    groups=[]; start=nz[0]; prev=nz[0]
    for k in nz[1:]:
        if k-prev>20: groups.append((start,prev+1,prev+1-start)); start=k
        prev=k
    groups.append((start,prev+1,prev+1-start))
    print("thr frac",frac,"groups",groups)

card=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/receiver-card.json'))
print("card",card)
alpha=card['alphabet']; low=card['low_nominal_hz']; high=card['high_nominal_hz']
nom=card['nominal_pilot_samples']; sync=card['sync']; payload_n=card['payload_symbols']
# factor: 656/640 = 820/800 = 41/40
for r in [41/40, 656/640, 820/800]:
    print("r",r)
# determine exact burst lengths from pilot with adaptive: use envelope (abs signal) smoothing
# Burst boundaries: use first/last index where |D|>thr
