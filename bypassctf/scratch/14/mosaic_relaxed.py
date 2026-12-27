import re, json, base64, numpy as np, time
from collections import Counter
exec(open('/home/thinh/ctf/bypassctf/scratch/14/mosaic_solver.py').read().split("# color arrays")[0])
# recompute direct compatibility
flat={}
for s in range(NS):
    flat[s]={d:state_edges[s][d].astype(np.int16).ravel() for d in ('top','right','bottom','left')}
TH=card['threshold']
def dist_vec(a,b): return int(np.abs(a-b).sum())  # direct no reverse
HR=[0]*NS; VD=[0]*NS
for s in range(NS):
    fr=flat[s]['right']; fb=flat[s]['bottom']; mr=0; mv=0
    for t in range(NS):
        if dist_vec(fr,flat[t]['left'])<=TH: mr|=1<<t
        if dist_vec(fb,flat[t]['top'])<=TH: mv|=1<<t
    HR[s]=mr; VD[s]=mv
HL=[0]*NS; VU=[0]*NS
for s in range(NS):
    x=HR[s]
    while x:
        lsb=x&-x; t=lsb.bit_length()-1; x-=lsb; HL[t]|=1<<s
for s in range(NS):
    x=VD[s]
    while x:
        lsb=x&-x; t=lsb.bit_length()-1; x-=lsb; VU[t]|=1<<s
print("direct compat avg HR",sum(x.bit_count() for x in HR)/NS,"VD",sum(x.bit_count() for x in VD)/NS)
# relaxed domains: corner positions (0,0 anchor only, other corners other 2-dark), edge noncorner 1-dark all 4 orientations, interior 0-dark all
G=card['size']; anchor=card['anchor']
two=[t for t in tids if len(state_dark[tidx[t]*4])==2]  # darkdirs same for any k; use k0
one=[t for t in tids if len(state_dark[tidx[t]*4])==1]
zero=[t for t in tids if len(state_dark[tidx[t]*4])==0]
print("counts",len(two),len(one),len(zero))
def all_states(tlist):
    m=0
    for t in tlist:
        for k in range(4): m|=1<<(tidx[t]*4+k)
    return m
anchormask=0
for k in range(4): anchormask|=1<<(tidx[anchor]*4+k)
other2=[t for t in two if t!=anchor]
dom=[[0]*G for _ in range(G)]
for r in range(G):
    for c in range(G):
        if r in (0,G-1) and c in (0,G-1):
            dom[r][c]=anchormask if (r==0 and c==0) else all_states(other2)
        elif r in (0,G-1) or c in (0,G-1):
            dom[r][c]=all_states(one)
        else:
            dom[r][c]=all_states(zero)
tile_masks=[0]*len(tids)
for t in range(len(tids)):
    for k in range(4): tile_masks[t]|=1<<(t*4+k)
def filter_dom(dombits,rel,other):
    new=0; x=dombits
    while x:
        lsb=x&-x; s=lsb.bit_length()-1; x-=lsb
        if rel[s]&other: new|=lsb
    return new
def propagate(dom):
    while True:
        changed=False
        for r in range(G):
            for c in range(G-1):
                A=dom[r][c]; B=dom[r][c+1]
                nA=filter_dom(A,HR,B)
                if nA!=A:
                    if nA==0: return False
                    dom[r][c]=nA; A=nA; changed=True
                nB=filter_dom(B,HL,A)
                if nB!=B:
                    if nB==0: return False
                    dom[r][c+1]=nB; B=nB; changed=True
        for r in range(G-1):
            for c in range(G):
                A=dom[r][c]; B=dom[r+1][c]
                nA=filter_dom(A,VD,B)
                if nA!=A:
                    if nA==0: return False
                    dom[r][c]=nA; A=nA; changed=True
                nB=filter_dom(B,VU,A)
                if nB!=B:
                    if nB==0: return False
                    dom[r+1][c]=nB; B=nB; changed=True
        # all-different tiles
        cells_with={t:[] for t in range(len(tids))}
        for r in range(G):
            for c in range(G):
                x=dom[r][c]; ts=set()
                while x:
                    lsb=x&-x; s=lsb.bit_length()-1; x-=lsb; ts.add(s//4)
                for t in ts: cells_with[t].append((r,c))
        for t in range(len(tids)):
            cs=cells_with[t]
            if not cs: return False
            if len(cs)==1:
                r,c=cs[0]; nd=dom[r][c]&tile_masks[t]
                if nd!=dom[r][c]:
                    if nd==0: return False
                    dom[r][c]=nd; changed=True
        for r in range(G):
            for c in range(G):
                x=dom[r][c]; ts=set()
                while x:
                    lsb=x&-x; s=lsb.bit_length()-1; x-=lsb; ts.add(s//4)
                if len(ts)==1:
                    t=next(iter(ts))
                    for r2 in range(G):
                        for c2 in range(G):
                            if r2==r and c2==c: continue
                            if dom[r2][c2]&tile_masks[t]:
                                nd=dom[r2][c2]&~tile_masks[t]
                                if nd==0: return False
                                dom[r2][c2]=nd; changed=True
        if not changed: return True
t0=time.time()
ok=propagate(dom)
print("propagate ok",ok,"time",time.time()-t0)
for r in range(G): print([dom[r][c].bit_count() for c in range(G)])
