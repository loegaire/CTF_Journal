import re, json, base64, numpy as np, time
from collections import Counter

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_040.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
js=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])
card=None; tiles_b64={}
for it in js:
    if it['name']=='mural-card.json': card=it['json']
    elif it['name'].startswith('tiles/'):
        tid=re.search(r'tiles/([A-Z0-9]+)\.ppm',it['name']).group(1)
        tiles_b64[tid]=base64.b64decode(it['base64'])
def parse_ppm(data):
    i=2; toks=[]
    while len(toks)<3:
        while data[i] in b' \t\r\n': i+=1
        j=i
        while data[j] not in b' \t\r\n': j+=1
        toks.append(int(data[i:j])); i=j
    i+=1; W,H,mx=toks
    return np.frombuffer(data[i:i+W*H*3],dtype=np.uint8).reshape(H,W,3)
tiles={tid:parse_ppm(d) for tid,d in tiles_b64.items()}
tids=sorted(tiles); tidx={t:i for i,t in enumerate(tids)}
def rot_cw(im,k): return np.rot90(im,(4-k)%4)
def edges(im):
    return {'top':im[0,1:-1], 'right':im[1:-1,-1], 'bottom':im[-1,1:-1][::-1], 'left':im[1:-1,0][::-1]}
def darkdirs(im):
    E=edges(im); return frozenset(k for k,v in E.items() if v.max()<=6)
# build states index = tidx*4 + k
NS=len(tids)*4
state_info=[]; state_edges=[]; state_dark=[]; state_tile=[]; state_k=[]
for t in tids:
    for k in range(4):
        imk=rot_cw(tiles[t],k); E=edges(imk); dd=darkdirs(imk)
        state_edges.append(E); state_dark.append(dd); state_tile.append(tidx[t]); state_k.append(k)
print("states",len(state_edges))
# color arrays for distance; precompute flattened int arrays for each state's four edges
flat={}
for s in range(NS):
    flat[s]={d:state_edges[s][d].astype(np.int16).ravel() for d in ('top','right','bottom','left')}
TH=card['threshold']
def dist_vec(a,b): return int(np.abs(a-b[::-1]).sum())
t0=time.time()
HR=[0]*NS; HL=[0]*NS; VD=[0]*NS; VU=[0]*NS
for s in range(NS):
    fr=flat[s]['right']; fb=flat[s]['bottom']
    maskR=0; maskV=0
    for t in range(NS):
        if dist_vec(fr, flat[t]['left'])<=TH: maskR|=1<<t
        if dist_vec(fb, flat[t]['top'])<=TH: maskV|=1<<t
    HR[s]=maskR; VD[s]=maskV
for s in range(0): pass
# HL[t] = bitset of states s where t in HR[s] (s left, t right)
for s in range(NS):
    x=HR[s]
    while x:
        lsb=x&-x; t=lsb.bit_length()-1; x-=lsb
        HL[t]|=1<<s
for s in range(NS):
    x=VD[s]
    while x:
        lsb=x&-x; t=lsb.bit_length()-1; x-=lsb
        VU[t]|=1<<s
print("compat built",time.time()-t0,"avg HR",sum(x.bit_count() for x in HR)/NS,"avg VD",sum(x.bit_count() for x in VD)/NS)
# cell domains 7x7 ints
G=card['size']; anchor=card['anchor']
two=[t for t in tids if len(darkdirs(tiles[t]))==2]
one=[t for t in tids if len(darkdirs(tiles[t]))==1]
zero=[t for t in tids if len(darkdirs(tiles[t]))==0]
print("two",len(two),"one",len(one),"zero",len(zero),"anchor",anchor)
def states_with(tile_filter, darkreq):
    mask=0
    for t in tile_filter:
        for k in range(4):
            if state_dark[tidx[t]*4+k]==darkreq: mask|=1<<(tidx[t]*4+k)
    return mask
dom=[[0]*G for _ in range(G)]
for r in range(G):
    for c in range(G):
        corner=(r in (0,G-1)) and (c in (0,G-1))
        edgeonly=(r in (0,G-1)) or (c in (0,G-1))
        if corner:
            req=frozenset((('top' if r==0 else 'bottom'),('left' if c==0 else 'right')))
            if r==0 and c==0:
                # anchor fixed: find its orientation with req
                mask=0
                for k in range(4):
                    if state_dark[tidx[anchor]*4+k]==req: mask|=1<<(tidx[anchor]*4+k)
                dom[r][c]=mask
            else:
                others=[t for t in two if t!=anchor]
                dom[r][c]=states_with(others,req)
        elif edgeonly:
            req=frozenset([('top' if r==0 else 'bottom') if (r in (0,G-1)) else ('left' if c==0 else 'right')])
            dom[r][c]=states_with(one,req)
        else:
            mask=0
            for t in zero:
                for k in range(4): mask|=1<<(tidx[t]*4+k)
            dom[r][c]=mask
print("domain sizes initial")
for r in range(G): print([dom[r][c].bit_count() for c in range(G)])
# tile masks
tile_masks=[0]*len(tids)
for t in range(len(tids)):
    for k in range(4): tile_masks[t]|=1<<(t*4+k)
def filter_dom(dombits, rel, other):
    new=0; x=dombits
    while x:
        lsb=x&-x; s=lsb.bit_length()-1; x-=lsb
        if rel[s] & other: new|=lsb
    return new
def propagate(dom, verbose=False):
    rounds=0
    while True:
        rounds+=1; changed=False
        # horizontal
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
        # vertical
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
        # all-different: tiles with single possible cell; cells with single possible tile
        cells_with={t:[] for t in range(len(tids))}
        for r in range(G):
            for c in range(G):
                d=dom[r][c]
                # find tiles present: loop bits
                x=d; tiles_present=set()
                while x:
                    lsb=x&-x; s=lsb.bit_length()-1; x-=lsb
                    tiles_present.add(s//4)
                for t in tiles_present: cells_with[t].append((r,c))
        for t in range(len(tids)):
            cs=cells_with[t]
            if len(cs)==0: return False
            if len(cs)==1:
                r,c=cs[0]; new=dom[r][c]&tile_masks[t]
                if new!=dom[r][c]:
                    if new==0: return False
                    dom[r][c]=new; changed=True
        # cells with single tile: remove that tile elsewhere
        for r in range(G):
            for c in range(G):
                d=dom[r][c]; x=d; tiles_present=set()
                while x:
                    lsb=x&-x; s=lsb.bit_length()-1; x-=lsb
                    tiles_present.add(s//4)
                if len(tiles_present)==1:
                    t=next(iter(tiles_present))
                    for r2 in range(G):
                        for c2 in range(G):
                            if r2==r and c2==c: continue
                            if dom[r2][c2]&tile_masks[t]:
                                nd=dom[r2][c2]&~tile_masks[t]
                                if nd==0: return False
                                dom[r2][c2]=nd; changed=True
        if not changed: return True
ok=propagate(dom,verbose=True)
print("propagate ok",ok)
print("domain sizes after propagation:")
for r in range(G): print([dom[r][c].bit_count() for c in range(G)])
