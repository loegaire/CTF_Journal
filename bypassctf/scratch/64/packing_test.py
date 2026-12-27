import sys; sys.path.insert(0,"/home/thinh/.local/lib/python3.14/site-packages")
import numpy as np
from itertools import permutations
nR=np.load('nR.npy')%4; A=np.load('A_aligned.npy')%4; D=((A-nR)%4)
M=23
def d4(nm,x,y):
    return {'id':(x,y),'r90':(M-y,x),'r180':(M-x,M-y),'r270':(y,M-x),'fh':(M-x,y),'fv':(x,M-y),'tp':(y,x),'at':(M-y,M-x)}[nm]
def untr(t,nm,inv):
    tr=np.zeros((24,24),dtype=int)
    for y in range(24):
        for x in range(24):
            ox,oy=d4(nm,x,y); tr[y,x]=inv[int(t[oy,ox])]
    return tr
def tile(k):
    r,c=map(int,k.split(',')); return D[72+24*r:72+24*r+24, 56+24*c:56+24*c+24]
# packing functions returning 64 bytes
def pk_row4(tr):
    out=[]
    for y in range(4,20):
        for x in range(4,20,4):
            v=[int(tr[y,x+i]) for i in range(4)]
            out.append((v[0]<<6)|(v[1]<<4)|(v[2]<<2)|v[3])
    return bytes(out)
def pk_row4_rev(tr):
    out=[]
    for y in range(4,20):
        for x in range(4,20,4):
            v=[int(tr[y,x+3-i]) for i in range(4)]
            out.append((v[0]<<6)|(v[1]<<4)|(v[2]<<2)|v[3])
    return bytes(out)
def pk_2x2(tr,order):
    out=[]
    for y in range(4,20,2):
        for x in range(4,20,2):
            cells=[(0,0),(0,1),(1,0),(1,1)]
            v=[int(tr[y+cells[o][0],x+cells[o][1]]) for o in order]
            out.append((v[0]<<6)|(v[1]<<4)|(v[2]<<2)|v[3])
    return bytes(out)
def pk_row4_lsb(tr):
    # cells as LSB-first 2-bit: v0<<0|v1<<2|v2<<4|v3<<6
    out=[]
    for y in range(4,20):
        for x in range(4,20,4):
            v=[int(tr[y,x+i]) for i in range(4)]
            out.append((v[0])|(v[1]<<2)|(v[2]<<4)|(v[3]<<6))
    return bytes(out)
def pk_col4(tr):
    out=[]
    for x in range(4,20):
        for y in range(4,20,4):
            v=[int(tr[y+i,x]) for i in range(4)]
            out.append((v[0]<<6)|(v[1]<<4)|(v[2]<<2)|v[3])
    return bytes(out)
PACKINGS={
 'row4':pk_row4, 'row4_rev':pk_row4_rev, 'row4_lsb':pk_row4_lsb, 'col4':pk_col4,
 '2x2_TL_TR_BL_BR':lambda tr:pk_2x2(tr,[0,1,2,3]),
 '2x2_TL_BL_TR_BR':lambda tr:pk_2x2(tr,[0,2,1,3]),
 '2x2_BR_BL_TR_TL':lambda tr:pk_2x2(tr,[3,2,1,0]),
}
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
def show(k,nm,pi):
    inv=[0]*4
    for v,pv in enumerate(pi): inv[pv]=v
    tr=untr(tile(k),nm,inv)
    print('###',k,nm,pi)
    for pname,fn in PACKINGS.items():
        core=fn(tr)
        rec=core[10:64]
        cs=candsets(rec,pi,inv)
        # print candidate letters joined
        prs=[]
        for c in cs:
            pr=''.join(chr(v) for v in sorted(c) if 32<=v<127)
            prs.append(pr)
        print(f'  {pname:16s}:', ' '.join(prs))
for k,nm,pi in [('3,9','id',(0,1,2,3)),('2,7','fv',(1,2,3,0))]:
    show(k,nm,pi)
