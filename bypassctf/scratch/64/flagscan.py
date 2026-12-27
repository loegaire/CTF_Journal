import numpy as np
from itertools import permutations, combinations
nR=np.load('nR.npy')%4; A=np.load('A_aligned.npy')%4; D=((A-nR)%4)
NAMES=['id','r90','r180','r270','fh','fv','tp','at']; M=23
def d4(nm,x,y):
    return {'id':(x,y),'r90':(M-y,x),'r180':(M-x,M-y),'r270':(y,M-x),'fh':(M-x,y),'fv':(x,M-y),'tp':(y,x),'at':(M-y,M-x)}[nm]
CORNERS=[((1,1),3),((22,1),2),((22,22),1),((1,22),0)]
def untr(t,nm,inv):
    tr=np.zeros((24,24),dtype=int)
    for y in range(24):
        for x in range(24):
            ox,oy=d4(nm,x,y); tr[y,x]=inv[int(t[oy,ox])]
    return tr
def core_rm(tr):
    out=bytearray()
    for y in range(4,20):
        for x in range(4,20,4):
            v=[int(tr[y,x+i]) for i in range(4)]
            out.append((v[0]<<6)|(v[1]<<4)|(v[2]<<2)|v[3])
    return bytes(out)
def readings(t):
    for nm in NAMES:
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
                yield nm,pi,dmg,inv,(obs,)
def tile(X,r,c): return X[72+24*r:72+24*r+24, 56+24*c:56+24*c+24]
MASKS=[0x80,0x20,0x08,0x02]
SUBSETS=[]
for k in range(5):
    for comb in combinations(MASKS,k):
        m=0
        for c in comb: m|=c
        SUBSETS.append(m)
SUBSETS=sorted(set(SUBSETS))
def cands(b): return sorted(set((b^m) for m in SUBSETS))
PAT=b'BYPASS_CTF{'
# search in receipts (core[10:64]) and in full core
hits=[]
for r in range(10):
    for c in range(10):
        t=tile(D,r,c)
        for nm,pi,dmg,inv,_ in readings(t):
            core=core_rm(untr(t,nm,inv))
            for field,name in [(core[10:64],'rec'),(core,'core')]:
                for off in range(len(field)-len(PAT)+1):
                    ok=all(PAT[i] in cands(field[off+i]) for i in range(len(PAT)))
                    if ok:
                        hits.append((f'{r},{c}',nm,pi,dmg,name,off))
print('flag pattern hits:',hits[:20], 'total',len(hits))
# Also relaxed: search 'BYPASS' or 'CTF'
for pat in [b'BYPASS',b'CTF{',b'flag',b'FLAG']:
    h=[]
    for r in range(10):
        for c in range(10):
            t=tile(D,r,c)
            for nm,pi,dmg,inv,_ in readings(t):
                core=core_rm(untr(t,nm,inv))
                for off in range(len(core)-len(pat)+1):
                    if all(pat[i] in cands(core[off+i]) for i in range(len(pat))):
                        h.append((f'{r},{c}',nm,pi,dmg,off))
    print(pat, 'hits', len(h), h[:10])
