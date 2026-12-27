import sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/64')
import numpy as np, json
from itertools import permutations
from lm_decode import viterbi
nR=np.load('nR.npy')%4; A=np.load('A_aligned.npy')%4; D=((A-nR)%4)
M=23
def d4(nm,x,y):
    return {'id':(x,y),'r90':(M-y,x),'r180':(M-x,M-y),'r270':(y,M-x),'fh':(M-x,y),'fv':(x,M-y),'tp':(y,x),'at':(M-y,M-x)}[nm]
CORNERS=[((1,1),3),((22,1),2),((22,22),1),((1,22),0)]
EDGES={'N':[(4+i,0) for i in range(15)],'E':[(23,4+i) for i in range(15)],'S':[(4+i,23) for i in range(15)],'W':[(0,4+i) for i in range(15)]}
DPOS=[2,4,5,6,8,9,10,11,12,13,14]
def enc(data):
    w=0
    for k,p in enumerate(DPOS):
        if (data>>k)&1: w|=1<<p
    for j,p in enumerate((0,1,3,7)):
        par=0
        for i in range(15):
            if i!=p and ((i+1)&(1<<j)): par^=(w>>i)&1
        if par: w|=1<<p
    return w
CB=[0,3,5,6,8,11,13,14,17]
CODES=[enc(c) for c in CB]
def neard(w): return min(bin(w^cw).count('1') for cw in CODES)
def untr(t,nm,inv):
    tr=np.zeros((24,24),dtype=int)
    for y in range(24):
        for x in range(24):
            ox,oy=d4(nm,x,y); tr[y,x]=inv[int(t[oy,ox])]
    return tr
def core_rm(tr):
    out=[]
    for y in range(4,20):
        for x in range(4,20,4):
            v=[int(tr[y,x+i]) for i in range(4)]
            out.append((v[0]<<6)|(v[1]<<4)|(v[2]<<2)|v[3])
    return bytes(out)
def readings(t):
    for nm in ['id','r90','r180','r270','fh','fv','tp','at']:
        obs={}
        for (x,y),v in CORNERS:
            ox,oy=d4(nm,x,y); obs[v]=int(t[oy,ox])
        for pi in permutations(range(4)):
            dmg=0; good=True
            for v in range(4):
                o=obs[v]; pv=pi[v]
                if o==pv: continue
                if o==(pv^2): dmg+=1; continue
                good=False; break
            if good and dmg<=2:
                inv=[0]*4
                for v,pv in enumerate(pi): inv[pv]=v
                yield nm,tuple(pi),dmg,inv
def tile(k):
    r,c=map(int,k.split(',')); return D[72+24*r:72+24*r+24, 56+24*c:56+24*c+24]
def candsets(rec,pi,inv):
    dmap=[inv[pi[c]^2] for c in range(4)]
    out=[]
    for b in rec:
        cells=[(b>>6)&3,(b>>4)&3,(b>>2)&3,b&3]
        s=set()
        for S in range(16):
            v=[dmap[cells[i]] if (S>>i&1) else cells[i] for i in range(4)]
            s.add((v[0]<<6)|(v[1]<<4)|(v[2]<<2)|v[3])
        out.append(s)
    return out
if __name__=='__main__':
    for k in sys.argv[1:]:
        t=tile(k); rows=[]
        for nm,pi,dmg,inv in readings(t):
            tr=untr(t,nm,inv)
            # seam validity
            ok=True
            for e in 'NESW':
                w=sum((1 if int(tr[y,x])==1 else 0)<<i for i,(x,y) in enumerate(EDGES[e]))
                if neard(w)>2: ok=False; break
            rec=core_rm(tr)[10:64]
            cs=candsets(rec,pi,inv)
            sc,tx=viterbi(cs)
            rows.append((sc,ok,dmg,nm,pi,tx))
        rows.sort(reverse=True)
        print('###',k)
        for sc,ok,dmg,nm,pi,tx in rows[:5]:
            print(f'  {sc:8.1f} seamok={ok} dmg={dmg} {nm:4s} {pi} :: {tx!r}')
