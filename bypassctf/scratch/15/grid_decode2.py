import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1).astype(np.float64); N=len(sig)
LOW=[697,770,852,941]; HIGH=[1209,1336,1477,1633]
FREQS=np.array(LOW+HIGH)*8000/8200

def decode_at(pos, half=140):
    a=max(0,pos-half); b=min(N,pos+half)
    seg=sig[a:b]; n=len(seg); w=np.hanning(n); tt=np.arange(n)
    E=np.exp(-2j*np.pi*np.outer(FREQS,tt)/sr)
    p=np.abs(E@(seg*w))**2
    li=int(np.argmax(p[:4])); hi=int(np.argmax(p[4:]))
    conf=(p[li]+p[4+hi])/(p.sum()+1e-12)
    return li*4+hi, conf

# from edges.py env runs
env_runs=[(223,10093),(10446,64220),(64682,118337),(118770,172421),(172782,226433),(226819,258949),(259369,313144),(313603,367252),(367636,421415)]
# bursts 1..8: (n, startL)
specs=[(97,True),(97,False),(97,False),(97,False),(58,True),(97,True),(97,False),(97,True)]

all_bursts=[]
# pilot
syms=[];confs=[]
for k in range(16):
    v,cf=decode_at(240+k*615+307); syms.append(v); confs.append(cf)
all_bursts.append(('pilot',syms,confs))

for i,((es,ee),(n,startL)) in enumerate(zip(env_runs[1:],specs)):
    # estimate b0: search small range around es+17 for best boundary consistency: maximize mean conf of inner centers AND check edges
    best=None
    for b0 in range(es-30, es+50):
        cfs=[]; dd=[]
        for k in range(n):
            if startL: off=(k//2)*1107+(307 if k%2==0 else 861)
            else: off=(k//2)*1107+(246 if k%2==0 else 615+307)
            v,cf=decode_at(b0+off); cfs.append(cf)
        sc=np.mean(cfs)
        if best is None or sc>best[0]: best=(sc,b0)
    sc,b0=best
    syms=[];confs=[];centers=[]
    for k in range(n):
        if startL: off=(k//2)*1107+(307 if k%2==0 else 861)
        else: off=(k//2)*1107+(246 if k%2==0 else 615+307)
        v,cf=decode_at(b0+off); syms.append(v); confs.append(cf); centers.append(b0+off)
    endmodel=b0 + ((n//2)*1107 + (0 if n%2==0 else (615 if startL else 492)))
    print(f"burst {i+1}: n={n} startL={startL} b0={b0} env={es}..{ee} model_end={endmodel} env_end={ee} delta={endmodel-ee}")
    print("  hex:", ''.join('%X'%v for v in syms))
    print("  minconf:", round(min(confs),2))
    all_bursts.append((f'burst{i+1}',syms,confs))

import json
json.dump([{'name':nm,'syms':s} for nm,s,c in all_bursts], open('bursts_symbols.json','w'))
