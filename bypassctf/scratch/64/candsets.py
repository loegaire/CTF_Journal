import numpy as np, json, sys
from itertools import permutations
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
    out=[]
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
                yield nm,tuple(pi),dmg,inv
def tile(X,r,c): return X[72+24*r:72+24*r+24, 56+24*c:56+24*c+24]
def candsets(rec,pi,inv):
    out=[]
    dmap=[inv[pi[c]^2] for c in range(4)]
    for b in rec:
        cells=[(b>>6)&3,(b>>4)&3,(b>>2)&3,b&3]
        s=set()
        for S in range(16):
            v=[dmap[cells[i]] if (S>>i&1) else cells[i] for i in range(4)]
            s.add((v[0]<<6)|(v[1]<<4)|(v[2]<<2)|v[3])
        out.append(s)
    return out
if __name__=='__main__':
    k=sys.argv[1]; nm,pi,dmg=[eval(x) for x in sys.argv[2:5]] if len(sys.argv)>4 else (None,None,None)
    r,c=map(int,k.split(','))
    t=tile(D,r,c)
    for nm2,pi2,dmg2,inv in readings(t):
        if nm and (nm2!=nm or pi2!=pi or dmg2!=dmg): continue
        rec=core_rm(untr(t,nm2,inv))[10:64]
        cs=candsets(rec,pi2,inv)
        print(f'=== {k} {nm2} {pi2} dmg={dmg2}')
        for i,(b,s) in enumerate(zip(rec,cs)):
            pr=''.join(chr(v) for v in sorted(s) if 32<=v<127)
            print(f'{i:2d}: {b:3d} raw={chr(b) if 32<=b<127 else "."} cands=[{pr}]')
        break
