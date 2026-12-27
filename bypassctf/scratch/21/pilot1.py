import struct, math, wave
def read_wav(path):
    w=wave.open(path,'rb')
    nch=w.getnchannels(); sw=w.getsampwidth(); rate=w.getframerate(); n=w.getnframes()
    raw=w.readframes(n); w.close()
    assert sw==2
    vals=struct.unpack('<%dh'%(n*nch), raw)
    L=vals[0::nch]; R=vals[1::nch]
    return rate, L, R
rate,L,R=read_wav('/home/thinh/ctf/bypassctf/scratch/21/pilot.wav')
D=[a-b for a,b in zip(L,R)]
print("rate",rate,"n",len(D),"max|D|",max(abs(x) for x in D),"rms",(sum(x*x for x in D)/len(D))**0.5)
# find nonzero regions (abs > threshold)
thr=max(abs(x) for x in D)*0.2
spans=[]; inseg=False
for i,x in enumerate(D):
    if abs(x)>thr and not inseg: start=i; inseg=True
    elif abs(x)<=thr and inseg: spans.append((start,i,i-start)); inseg=False
if inseg: spans.append((start,len(D),len(D)-start))
print("spans:",spans)
# rms per block of 100 samples
for i in range(0,len(D),100):
    seg=D[i:i+100]
    rms=(sum(x*x for x in seg)/len(seg))**0.5
    print(i, round(rms,1), end=' | ')
print()
# frequencies via DFT at candidate scaled freqs: estimate dominant freq of each burst
def goertzel(x, f, rate):
    w=2*math.pi*f/rate
    c=2*math.cos(w)
    s0=s1=s2=0.0
    for v in x:
        s0=v+c*s1-s2; s2=s1; s1=s0
    return s1*s1+s2*s2-c*s1*s2
for (a,b,ln) in spans:
    seg=D[a:b]
    # scan 300..2200 Hz for peak
    best=[]
    for f in range(300,2201,2):
        p=goertzel(seg,f,rate)
        best.append((p,f))
    best.sort(reverse=True)
    print("span",a,b,ln,"top freqs",[(f,round(p/1e9,2)) for p,f in best[:8]])
