import os, json, collections, sys
base='/home/thinh/ctf/bypassctf/scratch/21'
card=json.load(open(base+'/seq21_mural-card.json'))
threshold=card['threshold']; N=card['size']; anchor=card['anchor']
def read_ppm(path):
    data=open(path,'rb').read(); idx=2; vals=[]
    while len(vals)<3:
        while data[idx] in b' \t\r\n': idx+=1
        start=idx
        while data[idx] not in b' \t\r\n': idx+=1
        vals.append(int(data[start:idx]))
    idx+=1
    w,h,mx=vals
    return w,h,data[idx:idx+w*h*3]
def px(im,w,r,c):
    i=(r*w+c)*3; return im[i],im[i+1],im[i+2]
def edges_orig(im,w,h):
    T=[px(im,w,0,c) for c in range(1,w-1)]
    R=[px(im,w,r,w-1) for r in range(1,h-1)]
    B=[px(im,w,h-1,c) for c in range(w-2,0,-1)]
    L=[px(im,w,r,0) for r in range(h-2,0,-1)]
    return [T,R,B,L]
tilefiles=sorted(f for f in os.listdir(base) if f.startswith('seq21_tiles_') and f.endswith('.ppm'))
tiles={}
for f in tilefiles:
    tid=f[len('seq21_tiles_'):-4]
    w,h,im=read_ppm(os.path.join(base,f)); tiles[tid]=(w,h,im)
def dark(e): return all(max(p)<=6 for p in e)
def rot_edges(oe,k):
    T,R,B,L=oe
    return {0:[T,R,B,L],1:[L,T,R,B],2:[B,L,T,R],3:[R,B,L,T]}[k]
def dist(e1,e2):
    s=0
    for i in range(22):
        a=e1[i]; b=e2[21-i]
        s+=abs(a[0]-b[0])+abs(a[1]-b[1])+abs(a[2]-b[2])
    return s
tids=sorted(tiles)
P=[]  # placements list of (tid,k, edges[4])
for tid in tids:
    w,h,im=tiles[tid]; oe=edges_orig(im,w,h)
    for k in range(4):
        P.append((tid,k,rot_edges(oe,k)))
PIN={}
for i,(tid,k,e) in enumerate(P): PIN[(tid,k)]=i
print("placements",len(P))
# border requirements per cell
def border_req(r,c):
    req=set()
    if r==0: req.add(0)  # top
    if c==N-1: req.add(1)  # right
    if r==N-1: req.add(2)  # bottom
    if c==0: req.add(3)  # left
    return req
def placement_dark_sides(e):
    return {s for s in range(4) if dark(e[s])}
# initial domains
cells=[(r,c) for r in range(N) for c in range(N)]
dom={}
for cell in cells:
    r,c=cell; req=border_req(r,c)
    ds=[]
    for i,(tid,k,e) in enumerate(P):
        d=placement_dark_sides(e)
        if d==req: ds.append(i)
    dom[cell]=set(ds)
    print("cell",cell,"req",req,"domain size",len(ds))
# fix anchor at (0,0): must be (anchor, k) with dark sides == {top,left}
anchor_opts=[i for i in dom[(0,0)] if P[i][0]==anchor]
print("anchor options",[ (P[i][0],P[i][1]) for i in anchor_opts])
dom[(0,0)] &= set(anchor_opts)
# compatibility: compR[i] = set of j compatible when i is left, j is right (i.right vs j.left)
compR=[set() for _ in range(len(P))]
compB=[set() for _ in range(len(P))]
for i,(ti,ki,ei) in enumerate(P):
    if dark(ei[1]): continue
    for j,(tj,kj,ej) in enumerate(P):
        if ti==tj: continue
        if dark(ej[3]): continue
        if dist(ei[1],ej[3])<=threshold: compR[i].add(j)
    if dark(ei[2]): continue
    for j,(tj,kj,ej) in enumerate(P):
        if ti==tj: continue
        if dark(ej[0]): continue
        if dist(ei[2],ej[0])<=threshold: compB[i].add(j)
print("avg compR",sum(len(s) for s in compR)/len(compR),"avg compB",sum(len(s) for s in compB)/len(compB))
# reverse maps
compL=[set() for _ in range(len(P))]; compT=[set() for _ in range(len(P))]
for i in range(len(P)):
    for j in compR[i]: compL[j].add(i)
    for j in compB[i]: compT[j].add(i)
# tile of placement
tile_of=[P[i][0] for i in range(len(P))]
def propagate(dom):
    dom={k:set(v) for k,v in dom.items()}
    changed=True
    while changed:
        changed=False
        # tile uniqueness: for singleton cells, remove tile from other domains
        for cell,ds in list(dom.items()):
            if len(ds)==0: return None
            if len(ds)==1:
                t=tile_of[next(iter(ds))]
                for cell2,ds2 in dom.items():
                    if cell2==cell: continue
                    rem={p for p in ds2 if tile_of[p]==t}
                    if rem:
                        ds2-=rem; changed=True
                        if not ds2: return None
                    if rem: dom[cell2]=ds2
        # edge propagation
        for r in range(N):
            for c in range(N):
                cur=dom[(r,c)]
                # right neighbor
                if c+1<N:
                    nb=dom[(r,c+1)]
                    newcur={p for p in cur if compR[p]&nb}
                    if len(newcur)<len(cur): dom[(r,c)]=newcur; cur=newcur; changed=True
                    if not cur: return None
                    newnb={q for q in nb if compL[q]&cur}
                    if len(newnb)<len(nb): dom[(r,c+1)]=newnb; changed=True
                    if not newnb: return None
                if r+1<N:
                    nb=dom[(r+1,c)]
                    newcur={p for p in cur if compB[p]&nb}
                    if len(newcur)<len(cur): dom[(r,c)]=newcur; cur=newcur; changed=True
                    if not cur: return None
                    newnb={q for q in nb if compT[q]&cur}
                    if len(newnb)<len(nb): dom[(r+1,c)]=newnb; changed=True
                    if not newnb: return None
    return dom
d=propagate(dom)
print("after initial propagation:", "FAIL" if d is None else [(c,len(v)) for c,v in sorted(d.items())][:10])
if d is not None:
    print("domain sizes:",collections.Counter(len(v) for v in d.values()))
    # count total assignments if all singleton
    print("all singleton?",all(len(v)==1 for v in d.values()))
