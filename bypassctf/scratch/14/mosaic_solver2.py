import re, json, base64, numpy as np, time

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
tids=sorted(tiles); tidx={t:i for i,t in enumerate(tids)}; NTT=len(tids); NS=NTT*4
def rot_cw(im,k): return np.rot90(im,(4-k)%4)
def edges(im):
    return {'top':im[0,1:-1], 'right':im[1:-1,-1], 'bottom':im[-1,1:-1][::-1], 'left':im[1:-1,0][::-1]}
def darkdirs_from_edges(E): return frozenset(k for k,v in E.items() if v.max()<=6)
state_edges=[]; state_dark=[]; state_k=[]
for t in tids:
    for k in range(4):
        E=edges(rot_cw(tiles[t],k)); state_edges.append(E); state_dark.append(darkdirs_from_edges(E)); state_k.append(k)
TH=card['threshold']; G=card['size']; anchor=card['anchor']
def dproper(a,b):
    return int(np.abs(a.astype(np.int16)-b[::-1,:].astype(np.int16)).sum())
t0=time.time()
HR=[0]*NS; VD=[0]*NS
for s in range(NS):
    er=state_edges[s]['right']; eb=state_edges[s]['bottom']; mr=0; mv=0
    for t in range(NS):
        if dproper(er,state_edges[t]['left'])<=TH: mr|=1<<t
        if dproper(eb,state_edges[t]['top'])<=TH: mv|=1<<t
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
print("compat built",round(time.time()-t0,2),"avg HR",sum(x.bit_count() for x in HR)/NS,"avg VD",sum(x.bit_count() for x in VD)/NS)
# dark classes
two=[t for t in tids if len(state_dark[tidx[t]*4])==2]
one=[t for t in tids if len(state_dark[tidx[t]*4])==1]
zero=[t for t in tids if len(state_dark[tidx[t]*4])==0]
def states_with(tile_filter,darkreq):
    m=0
    for t in tile_filter:
        for k in range(4):
            if state_dark[tidx[t]*4+k]==darkreq: m|=1<<(tidx[t]*4+k)
    return m
dom=[[0]*G for _ in range(G)]
for r in range(G):
    for c in range(G):
        corner=(r in (0,G-1)) and (c in (0,G-1)); boundary=(r in (0,G-1)) or (c in (0,G-1))
        if corner:
            req=frozenset((( 'top' if r==0 else 'bottom'),('left' if c==0 else 'right')))
            if r==0 and c==0:
                dom[r][c]=states_with([anchor],req)
            else:
                dom[r][c]=states_with([t for t in two if t!=anchor],req)
        elif boundary:
            if r==0: req=frozenset({'top'})
            elif r==G-1: req=frozenset({'bottom'})
            elif c==0: req=frozenset({'left'})
            else: req=frozenset({'right'})
            dom[r][c]=states_with(one,req)
        else:
            dom[r][c]=states_with(zero,frozenset())
print("initial domain sizes",[[dom[r][c].bit_count() for c in range(G)] for r in range(G)])
tile_masks=[0]*NTT
for t in range(NTT):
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
                if nA==0: return False
                if nA!=A: dom[r][c]=nA; A=nA; changed=True
                nB=filter_dom(B,HL,A)
                if nB==0: return False
                if nB!=B: dom[r][c+1]=nB; B=nB; changed=True
        for r in range(G-1):
            for c in range(G):
                A=dom[r][c]; B=dom[r+1][c]
                nA=filter_dom(A,VD,B)
                if nA==0: return False
                if nA!=A: dom[r][c]=nA; A=nA; changed=True
                nB=filter_dom(B,VU,A)
                if nB==0: return False
                if nB!=B: dom[r+1][c]=nB; B=nB; changed=True
        cells_with={t:[] for t in range(NTT)}
        for r in range(G):
            for c in range(G):
                x=dom[r][c]; ts=set()
                while x:
                    lsb=x&-x; s=lsb.bit_length()-1; x-=lsb; ts.add(s//4)
                for t in ts: cells_with[t].append((r,c))
        for t in range(NTT):
            cs=cells_with[t]
            if not cs: return False
            if len(cs)==1:
                r,c=cs[0]; nd=dom[r][c]&tile_masks[t]
                if nd==0: return False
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
                                if nd==0: return False
                                dom[r2][c2]=nd; changed=True
        if not changed: return True
t0=time.time(); ok=propagate(dom)
print("propagate ok",ok,"time",round(time.time()-t0,2))
for r in range(G): print([dom[r][c].bit_count() for c in range(G)])
# DFS
nodes=0; t0=time.time()
def dfs(dom,depth=0):
    global nodes
    nodes+=1
    if not propagate(dom): return None
    # check solved: each cell domain has one state
    if all(dom[r][c].bit_count()==1 for r in range(G) for c in range(G)):
        return dom
    # choose cell with smallest domain >1
    best=None
    for r in range(G):
        for c in range(G):
            bc=dom[r][c].bit_count()
            if bc>1 and (best is None or bc<best[0]): best=(bc,r,c)
    if best is None: return None
    bc,r,c=best
    if depth<5 or nodes%100==0: print("depth",depth,"nodes",nodes,"branch",r,c,"size",bc,"elapsed",round(time.time()-t0,1),flush=True)
    x=dom[r][c]; opts=[]
    while x:
        lsb=x&-x; opts.append(lsb); x-=lsb
    for bit in opts:
        d2=[row[:] for row in dom]; d2[r][c]=bit
        res=dfs(d2,depth+1)
        if res is not None: return res
    return None
res=dfs(dom)
print("DFS done nodes",nodes,"elapsed",round(time.time()-t0,2),"found",res is not None)
if res is not None:
    grid=[[0]*G for _ in range(G)]
    out=[]
    for r in range(G):
        row=[]
        for c in range(G):
            s=(res[r][c]&-res[r][c]).bit_length()-1
            t=tids[s//4]; k=s%4; row.append((t,k)); out.append(f"{t}:{k}")
        grid[r]=row
    print("ANSWER:",','.join(out))
    open('mosaic_answer.txt','w').write(','.join(out))
