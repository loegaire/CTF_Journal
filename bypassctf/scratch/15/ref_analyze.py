import struct, sys, numpy as np
from scipy.io import wavfile

path=sys.argv[1]
raw=open(path,'rb').read()
pos=12; chunks={}
while pos+8<=len(raw):
    cid=raw[pos:pos+4].decode('ascii','replace'); csz=struct.unpack('<I',raw[pos+4:pos+8])[0]
    chunks[cid]=raw[pos+8:pos+8+csz]; pos+=8+csz+(csz%2)
pcm=np.frombuffer(chunks['data'],dtype='<i2').reshape(-1,2).astype(np.float64)
print("pcm", pcm.shape, "sr", 8000)
L=pcm[:,0]; R=pcm[:,1]
for nm,sig in [('mid',(L+R)/2),('side',(L-R)/2),('L',L),('R',R)]:
    print(nm, "std", round(sig.std(),1), "corr L,R", round(np.corrcoef(L,R)[0,1],3))
    # envelope
    from scipy import signal
    hp = sig - signal.filtfilt(*signal.butter(4, 500/(sr:=8000)/2), sig)
    env = np.sqrt(np.abs(signal.filtfilt(*signal.butter(4, 60/(sr/2)), hp**2)))
    above = env > 2500
    runs=[]; i=0; N=len(sig)
    while i<N:
        if above[i]:
            k=i
            while k<N and above[k]: k+=1
            if k-i>500: runs.append((i,k,k-i))
            i=k
        else: i+=1
    print("  runs:", runs[:12])
