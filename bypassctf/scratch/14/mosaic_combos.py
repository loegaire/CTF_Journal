import re, json, base64, numpy as np, time
exec(open('/home/thinh/ctf/bypassctf/scratch/14/mosaic_solver.py').read().split("# color arrays")[0])
flat={}
for s in range(NS):
    flat[s]={d:state_edges[s][d].astype(np.int16).ravel() for d in ('top','right','bottom','left')}
TH=card['threshold']; G=card['size']; anchor=card['anchor']; L=len(tids)
two=[t for t in tids if len(state_dark[tidx[t]*4])==2]
one=[t for t in tids if len(state_dark[tidx[t]*4])==1]
zero=[t for t in tids if len(state_dark[tidx[t]*4])==0]
def all_states(tlist):
    m=0
    for t in tlist:
        for k in range(4): m|=1<<(tidx[t]*4+k)
    return m
anchormask=0
for k in range(4): anchormask|=1<<(tidx[anchor]*4+k)
other2=[t for t in two if t!=anchor]
basedom=[[0]*G for _ in range(G)]
for r in range(G):
    for c in range(G):
        if r in (0,G-1) and c in (0,G-1): basedom[r][c]=anchormask if (r==0 and c==0) else all_states(other2)
        elif r in (0,G-1) or c in (0,G-1): basedom[r][c]=all_states(one)
        else: basedom[r][c]=all_states(zero)
tile_masks=[0]*L
for t in range(L):
    for k in range(4): tile_masks[t]|=1<<(t*4+k)
def filter_dom(dombits,rel,other):
    new=0; x=dombits
    while x:
        lsb=x&-x; s=lsb.bit_length()-1; x-=lsb
        if rel[s]&other: new|=lsb
    return new
def build(revH,revV):
    HR=[0]*NS; VD=[0]*NS
    for s in range(NS):
        fr=flat[s]['right']; fb=flat[s]['bottom']; mr=0; mv=0
        for t in range(NS):
            bl=flat[t]['left']; tt=flat[t]['top']
            if revH: bl=bl[::-1]
            if revV: tt=tt[::-1]
            if int(np.abs(fr-bl).sum())<=TH: mr|=1<<t
            if int(np.abs(fb-tt).sum())<=TH: mv|=1<<t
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
    return HR,HL,VD,VU
def run(HR,HL,VD,VU,dom):
    while True:
        changed=False
        for r in range(G):
            for c in range(G-1):
                A=dom[r][c]; B=dom[r][c+1]
                nA=filter_dom(A,HR,B)
                if nA==0: return False,('Hleft',r,c)
                if nA!=A: dom[r][c]=nA; A=nA; changed=True
                nB=filter_dom(B,HL,A)
                if nB==0: return False,('Hright',r,c)
                if nB!=B: dom[r][c+1]=nB; B=nB; changed=True
        for r in range(G-1):
            for c in range(G):
                A=dom[r][c]; B=dom[r+1][c]
                nA=filter_dom(A,VD,B)
                if nA==0: return False,('Vtop',r,c)
                if nA!=A: dom[r][c]=nA; A=nA; changed=True
                nB=filter_dom(B,VU,A)
                if nB==0: return False,('Vbot',r,c)
                if nB!=B: dom[r+1][c]=nB; B=nB; changed=True
        cells_with={t:[] for t in range(L)}
        for r in range(G):
            for c in range(G):
                x=dom[r][c]; ts=set()
                while x:
                    lsb=x&-x; s=lsb.bit_length()-1; x-=lsb; ts.add(s//4)
                for t in ts: cells_with[t].append((r,c))
        for t in range(L):
            cs=cells_with[t]
            if not cs: return False,('nocell',tids[t])
            if len(cs)==1:
                r,c=cs[0]; nd=dom[r][c]&tile_masks[t]
                if nd==0: return False,('tilerestrict',tids[t])
                if nd!=dom[r][c]: dom[r][c]=nd; changed=True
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
                                if nd==0: return False,('remove',tids[t],r2,c2)
                                dom[r2][c2]=nd; changed=True
        if not changed: return True,None
for revH in (False,True):
    for revV in (False,True):
        HR,HL,VD,VU=build(revH,revV)
        dom=[row[:] for row in basedom]
        ok,reason=run(HR,HL,VD,VU,dom)
        sizes=[dom[r][c].bit_count() for r in range(G) for c in range(G)]
        print("revH",revH,"revV",revV,"ok",ok,"reason",reason,"min/max",min(sizes),max(sizes),"sum",sum(sizes))
