import wave, json, numpy as np
card=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq7_terminal-card.json'))
codebook={
'5':(525,1200),'3':(525,1725),'E':(900,2250),'N':(375,1200),'Z':(375,1275),'7':(900,1725),
'C':(375,1500),'S':(675,1275),'V':(375,2250),'Q':(675,1425),'R':(375,1125),'P':(375,1725),
'L':(675,1125),'F':(675,1200),'2':(900,1950),'Y':(675,1950),'U':(900,1500),'B':(675,2250),
'4':(900,1125),'J':(525,1275),'K':(900,1425),'8':(525,1950),'W':(900,1200),'H':(525,1500),
'M':(375,1425),'T':(525,2250),'9':(375,1950),'G':(675,1725),'6':(525,1125),'A':(900,1275),
'D':(525,1425),'X':(675,1500)}
r=624/640
cands=card['nominal_frequency_candidates']
meas=[f/r for f in cands]
def load(path):
    w=wave.open(path,'rb'); n=w.getnframes(); rate=w.getframerate(); raw=w.readframes(n); w.close()
    return rate, np.frombuffer(raw,dtype='<i2').astype(np.float64)
rate,x=load('/home/thinh/ctf/bypassctf/scratch/21/seq7_recording.wav')
N=len(x); print("N",N,"max",np.max(np.abs(x)),"min",np.min(x))
thr=0.01*np.max(np.abs(x))
nz=np.where(np.abs(x)>thr)[0]
print("first nonzero",nz[0],"last nonzero",nz[-1],"count",len(nz))
# energy in blocks of 100
for i in range(0,N,1000):
    seg=x[i:i+1000]; print(i, int(np.max(np.abs(seg))), end=' | ')
print()
# classification helper using middle of window
def classify(seg):
    n=np.arange(len(seg))
    e=np.array([abs(np.dot(seg,np.exp(-2j*np.pi*f*n/rate))) for f in meas])
    top=np.argsort(e)[::-1][:2]
    nom=tuple(sorted(round(meas[int(i)]*r) for i in top))
    # find symbol
    for ch,pair in codebook.items():
        if pair==nom: return ch, e
    return '?', e
# scan windows of 120 samples at step 60 to find approximate symbol regions
labels=[]
for s in range(0,N-120,60):
    ch,_=classify(x[s:s+120])
    labels.append((s,ch))
# compress runs
runs=[]
cur=None
for s,ch in labels:
    if cur is None or ch!=cur[0]:
        if cur is not None: runs.append((cur[1],s,cur[0]))
        cur=[ch,s]
    cur=[ch,cur[1]]
runs.append((cur[1],N,cur[0]))
print("num runs",len(runs))
for a,b,ch in runs[:20]: print(f"  {a:5d}..{b:5d} len {b-a:4d} {ch}")
