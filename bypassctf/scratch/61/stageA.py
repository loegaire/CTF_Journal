import wave,numpy as np,json,pickle,time
from collections import Counter,defaultdict
w=wave.open('artifacts/files/61_Mercys_Last_Resonance.wav','rb')
data=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,2).astype(np.int64)
acq=data[3292800:]
sync=[(1452,-721),(-337,1371),(1980,801),(-1721,-924),(655,2311),(-2129,467),(980,-1791),(129,2909),(-1827,182),(2451,-566),(472,1370)]
transforms=[(o,s1,s2) for o in [0,1] for s1 in [1,-1] for s2 in [1,-1]]
def apply(t,raw):
    o,s1,s2=t; x,y=raw
    return (s1*x,s2*y) if o==0 else (s1*y,s2*x)
passes={}
t0=time.time()
for p in range(240):
    slot=acq[p*8369:(p+1)*8369]
    hit=None
    for lag in range(32):
        for t in transforms:
            if all(apply(t,slot[lag+k])==sync[k] for k in range(11)):
                hit=(lag,t); break
        if hit: break
    if not hit: print('NO SYNC pass',p); continue
    lag,t=hit
    c=lambda off: tuple(int(v) for v in apply(t,slot[lag+off]))
    a1=c(11); a2=c(12)
    b=(a1[0]-1000)//73; r=(-700-a1[1])//41
    ok=(a1==(1000+73*b,-700-41*r) and a2==(-1200-13*r,400+31*b))
    if not ok: print('BAD ADDR pass',p,a1,a2,b,r)
    # calibration: 8 sources x3 replicas x5 frames
    M=[[None]*8 for _ in range(3)]  # M[t][s] = (I,Q)/2500
    damaged=0
    for s in range(8):
        reps=[]
        for k in range(3):
            fr=[c(13+(s*3+k)*5+j) for j in range(5)]
            reps.append(fr)
        # majority per frame
        good=[]
        for j in range(5):
            cnt=Counter(reps[k][j] for k in range(3))
            val,n=cnt.most_common(1)[0]
            good.append(val)
        # count damaged sample positions
        for k in range(3):
            if reps[k]!=good: damaged+=1
        if any(good[j]!=(0,0) for j in (3,4)): print('nonzero tail pass',p,'s',s,good)
        for tt in range(3):
            I,Q=good[tt]
            # divide by 2500
            if I%2500 or Q%2500:
                print('nondiv pass',p,'s',s,'t',tt,(I,Q))
            M[tt][s]=(I/2500,Q/2500)
    obs=[c(133+n) for n in range(8192)]
    passes[p]={'lag':lag,'t':t,'b':b,'r':r,'M':M,'obs':obs,'damaged':damaged}
print('decoded passes',len(passes),'time',time.time()-t0)
# coverage
br=Counter((v['b'],v['r']) for v in passes.values())
print('unique (b,r)',len(br),'min/max count',min(br.values()),max(br.values()))
missing=[(b,r) for b in range(24) for r in range(10) if (b,r) not in br]
print('missing',missing[:20])
# M values distribution
mvals=Counter()
for v in passes.values():
    for tt in range(3):
        for s in range(8): mvals[v['M'][tt][s]]+=1
print('unique M values',len(mvals))
print('M value counts',mvals.most_common(30))
# damaged per pass distribution
print('damaged samples per pass',Counter(v['damaged'] for v in passes.values()))
# erasure stats per bank
er=erased_coord=0; live_counts=Counter()
bybank=defaultdict(dict)
for p,v in passes.items(): bybank[v['b']][v['r']]=v
for b,recs in bybank.items():
    for n in range(8192):
        live=0
        for r in range(10):
            y=recs[r]['obs'][n]
            if y==(32767,32767): er+=1
            else:
                live+=1
                if y[0]==32767 or y[1]==32767: erased_coord+=1
        live_counts[live]+=1
print('erased frames',er,'partial marker frames',erased_coord,'live receiver count distribution',live_counts)
# save compact
pickle.dump(passes,open('scratch/61/passes.pkl','wb'))
