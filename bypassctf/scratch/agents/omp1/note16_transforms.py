import json, numpy as np, time, sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/agents/omp1')
from note16_screen2 import fastcheck, grid, n, divs, x0a, v0a, imp, N, ticks, sens, gains
j=json.load(open('note16.json'))['evidence'][0]['json']
def sim(rule, seq, dm='floor', sd=-1):
    X=np.empty((n,N+1),dtype=np.int64); V=np.empty((n,N+1),dtype=np.int64)
    x=x0a.copy(); v=v0a.copy(); X[:,0]=x; V[:,0]=v
    for t in range(N):
        im=seq[t]
        qo = (x//divs) if dm=='floor' else np.trunc(x/divs).astype(np.int64)
        if rule=='R1': vn=v+im+sd*qo; xn=x+vn
        elif rule=='R3': xn=x+v; qn=(xn//divs) if dm=='floor' else np.trunc(xn/divs).astype(np.int64); vn=v+im+sd*qn
        elif rule=='R6': vn=v+im; xn=x+vn; qn=(xn//divs) if dm=='floor' else np.trunc(xn/divs).astype(np.int64); vn=vn+sd*qn
        elif rule=='RX': vn=v+im+sd*qo; xn=x+v+im+sd*qo
        elif rule=='RY': vn=v+sd*qo; xn=x+vn+im
        elif rule=='RZ': vn=v+im+sd*qo; xn=x+v
        x,v=xn,vn; X[:,t+1]=x; V[:,t+1]=v
    return X,V
t0=time.time(); gb=(0,None)
seqs={'imp':imp,'neg':-imp,'rev':imp[::-1],'negrev':-imp[::-1]}
for sn,seq in seqs.items():
  for rule in ['R1','R3','R6','RX','RY','RZ']:
    for sd in (-1,1):
        X,V=sim(rule,seq,'floor',sd)
        for nm,Z in (('X',X),('V',V)):
            b=fastcheck(Z)
            if b[0]>gb[0] or b[0]>=20:
                gb=(b[0],(sn,rule,sd,nm,b[1])); print('BEST',gb,flush=True)
print('DONE',gb,round(time.time()-t0,1),flush=True)
