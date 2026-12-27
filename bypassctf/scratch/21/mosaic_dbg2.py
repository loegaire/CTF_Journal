import os, json, collections
base='/home/thinh/ctf/bypassctf/scratch/21'
card=json.load(open(base+'/seq21_mural-card.json'))
thr=card['threshold']; N=card['size']; anchor=card['anchor']
def read_ppm(path):
    data=open(path,'rb').read(); idx=2; vals=[]
    while len(vals)<3:
        while data[idx] in b' \t\r\n': idx+=1
        st=idx
        while data[idx] not in b' \t\r\n': idx+=1
        vals.append(int(data[st:idx]))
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
tiles={}
for f in sorted(os.listdir(base)):
    if f.startswith('seq21_tiles_') and f.endswith('.ppm'):
        tid=f[len('seq21_tiles_'):-4]
        w,h,im=read_ppm(os.path.join(base,f)); tiles[tid]=(w,h,im)
tids=sorted(tiles)
P=[]
for tid in tids:
    w,h,im=tiles[tid]; oe=edges_orig(im,w,h)
    for k in range(4):
        P.append((tid,k,{0:[oe[0],oe[1],oe[2],oe[3]],1:[oe[3],oe[0],oe[1],oe[2]],2:[oe[2],oe[3],oe[0],oe[1]],3:[oe[1],oe[2],oe[3],oe[0]]}[k]))
def dark(e): return all(max(p)<=6 for p in e)
def dist(e1,e2): return sum(abs(e1[i][0]-e2[21-i][0])+abs(e1[i][1]-e2[21-i][1])+abs(e1[i][2]-e2[21-i][2]) for i in range(22))
def req(r,c):
    s=set()
    if r==0: s.add(0)
    if c==N-1: s.add(1)
    if r==N-1: s.add(2)
    if c==0: s.add(3)
    return s
def dset(e): return {s for s in range(4) if dark(e[s])}
# check anchor compatibility independently
ai=[i for i,p in enumerate(P) if p[0]==anchor and p[1]==3][0]
print("anchor idx",ai,P[ai][0],P[ai][1],"darks",dset(P[ai][2]),"req(0,0)",req(0,0))
# neighbors for (0,1): req {T}
e_ar=P[ai][2][1]
c=0
for i,p in enumerate(P):
    if dset(p[2])=={0} and p[0]!=anchor and not dark(p[2][3]):
        d=dist(e_ar,p[2][3])
        if d<=thr:
            c+=1
            if c<12: print("  right nb (0,1) cand:",p[0],p[1],"dist",d)
print("total (0,1) compat with anchor:",c)
# (1,0) req {L}: anchor bottom = edge 2
c=0
for i,p in enumerate(P):
    if dset(p[2])=={3} and p[0]!=anchor and not dark(p[2][0]):
        d=dist(P[ai][2][2],p[2][0])
        if d<=thr:
            c+=1
            if c<12: print("  below nb (1,0) cand:",p[0],p[1],"dist",d)
print("total (1,0) compat with anchor:",c)
# what does anchor R edge look like vs all tile edges: min distances
print("anchor R edge first px:",P[ai][2][1][:3],"bottom first px:",P[ai][2][2][:3])
# check: for every single-dark orientation with dark at T, distances of L edges to anchor R
ds=sorted(dist(e_ar,p[2][3]) for p in P if dset(p[2])=={0} and p[0]!=anchor)
print("best 10 L-edge dists from single-dark T tiles:",ds[:10])

# ---- trace propagation ----
doms={}
for r in range(N):
    for c in range(N):
        rq=req(r,c)
        doms[(r,c)]={i for i,p in enumerate(P) if dset(p[2])==rq}
doms[(0,0)]={ai}
print("initial sizes:",collections.Counter(len(v) for v in doms.values()))
def report(step,doms):
    print(step, "min",min(len(v) for v in doms.values()), "sizes",collections.Counter(len(v) for v in doms.values()),
          "smallest cells:",sorted(((len(v),cell) for cell,v in doms.items()))[:8])
    return doms
changed=True; it=0
while changed:
    changed=False; it+=1
    # singleton tile removal
    for cell,ds in list(doms.items()):
        if len(ds)==1:
            t=P[next(iter(ds))][0]
            for cell2,ds2 in list(doms.items()):
                if cell2==cell: continue
                rem={p for p in ds2 if P[p][0]==t}
                if rem:
                    ds2-=rem; doms[cell2]=ds2; changed=True
                    if not ds2: print("EMPTY via tile-uniqueness at",cell2,"tile",t,"from singleton",cell); raise SystemExit
    # edge propagation
    for r in range(N):
        for c in range(N):
            cur=doms[(r,c)]
            for (dr,dc,ei,ej) in [(0,1,1,3),(1,0,2,0)]:
                r2,c2=r+dr,c+dc
                if r2>=N or c2>=N: continue
                nb=doms[(r2,c2)]
                newcur={p for p in cur if any((not dark(P[q][2][ej])) and (not dark(P[p][2][ei])) and dist(P[p][2][ei],P[q][2][ej])<=thr for q in nb) and P[p][0]!=0}
                # note dark already enforced by domains, but keep
                if len(newcur)<len(cur): doms[(r,c)]=newcur; changed=True; cur=newcur
                if not cur:
                    print("EMPTY at",(r,c),"via edge to",(r2,c2)); report("state",doms); raise SystemExit
                newnb={q for q in nb if any((not dark(P[p][2][ei])) and (not dark(P[q][2][ej])) and dist(P[p][2][ei],P[q][2][ej])<=thr for p in cur)}
                if len(newnb)<len(nb): doms[(r2,c2)]=newnb; changed=True
                if not newnb:
                    print("EMPTY at",(r2,c2),"via edge from",(r,c)); report("state",doms); raise SystemExit
    report(f"iter {it}",doms)

# ---- verify final assignment ----
print("="*30)
assign={cell:next(iter(v)) for cell,v in doms.items()}
tiles_used=[P[p][0] for p in assign.values()]
print("tiles distinct:",len(set(tiles_used))==49)
# verify adjacency
ok=True; bad=[]
for r in range(N):
    for c in range(N):
        p=assign[(r,c)]
        if c+1<N:
            q=assign[(r,c+1)]
            if dark(P[p][2][1]) or dark(P[q][2][3]) or dist(P[p][2][1],P[q][2][3])>thr:
                ok=False; bad.append(("H",(r,c),P[p][0],P[p][1],P[q][0],P[q][1]))
        if r+1<N:
            q=assign[(r+1,c)]
            if dark(P[p][2][2]) or dark(P[q][2][0]) or dist(P[p][2][2],P[q][2][0])>thr:
                ok=False; bad.append(("V",(r,c),P[p][0],P[p][1],P[q][0],P[q][1]))
print("adjacency ok:",ok,"bad:",bad[:5])
# border check: exterior edges dark
for r in range(N):
    for c in range(N):
        p=assign[(r,c)]; e=P[p][2]
        if r==0 and not dark(e[0]): print("top not dark",r,c)
        if r==N-1 and not dark(e[2]): print("bottom not dark",r,c)
        if c==0 and not dark(e[3]): print("left not dark",r,c)
        if c==N-1 and not dark(e[1]): print("right not dark",r,c)
# print grid
print("GRID:")
for r in range(N):
    print(" ".join(f"{P[assign[(r,c)]][0]}:{P[assign[(r,c)]][1]}" for c in range(N)))
ans=",".join(f"{P[assign[(r,c)]][0]}:{P[assign[(r,c)]][1]}" for r in range(N) for c in range(N))
print("ANSWER:",ans)
open(base+'/seq21_mosaic_answer.txt','w').write(ans)
print("written",len(ans),"chars")
