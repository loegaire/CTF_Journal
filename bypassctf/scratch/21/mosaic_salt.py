import sys, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
import numpy as np

prev=open('seq48_matching_answer.txt').read().strip()+"\n"+open('seq48_violet_answer.txt').read().strip()
blocks=chain.get_seq(49,prev)
fd={n:d for n,d in blocks[1][1]}
card=json.loads(fd['mural-card.json']); TH=card['threshold']; N=card['size']; anchor=card['anchor']

def parse_ppm(b):
    idx=2; vals=[]
    while len(vals)<3:
        while b[idx] in b' \t\r\n': idx+=1
        s=idx
        while b[idx] not in b' \t\r\n': idx+=1
        vals.append(int(b[s:idx]))
    idx+=1
    w,h,mx=vals
    return np.frombuffer(b[idx:idx+w*h*3],dtype=np.uint8).reshape(h,w,3).astype(np.int32)

names=sorted(n.split('/')[1][:-4] for n in fd if n.startswith('tiles/'))
imgs={n:parse_ppm(fd['tiles/'+n+'.ppm']) for n in names}
def rot(a,k): return np.rot90(a,-k)
def edges(a):
    return [a[0,1:23], a[1:23,23], a[23,22:0:-1], a[22:0:-1,0]]
def dark(e): return int(e.max())<=6

def allowed(tile,k,r,c):
    E=edges(rot(imgs[tile],k))
    out=[r==0, c==N-1, r==N-1, c==0]
    for s in range(4):
        if out[s] and not dark(E[s]): return False
        if (not out[s]) and dark(E[s]): return False
    return True

placements=[(n,k) for n in names for k in range(4)]
dom={}
for r in range(N):
    for c in range(N):
        dom[(r,c)]=set(p for p in placements if allowed(p[0],p[1],r,c))

# rotated images cache
R={(n,k):rot(imgs[n],k) for n,k in placements}

def dh(A,B):
    return int(np.abs(A[1:23,23,:]-B[1:23,0,:]).sum())
def dv(A,B):
    return int(np.abs(A[23,1:23,:]-B[0,1:23,:]).sum())

# stats: how many compatible pairs for each edge
stats_h=[]
for p in placements:
    A=R[p]
    cnt=sum(1 for q in placements if dh(A,R[q])<=TH and not dark(edges(R[q])[3]))
    stats_h.append(cnt)
print("horizontal-compatible counts: min",min(stats_h),"max",max(stats_h),"avg",sum(stats_h)/len(stats_h))
hist={}
for x in stats_h: hist[x]=hist.get(x,0)+1
print("hist",sorted(hist.items())[:20])

# DFS with forward checking
cells=[(r,c) for r in range(N) for c in range(N)]
# all-diff per tile, adjacency
import copy
sol=[None]*len(cells)
used=set()
nodes=0

# precompute neighbor indices
idx={cell:i for i,cell in enumerate(cells)}
def neighbors_h(i):
    r,c=cells[i]
    return idx[(r,c+1)] if c+1<N else None
def neighbors_v(i):
    r,c=cells[i]
    return idx[(r+1,c)] if r+1<N else None
def neighbors_left(i):
    r,c=cells[i]
    return idx[(r,c-1)] if c>0 else None
def neighbors_up(i):
    r,c=cells[i]
    return idx[(r-1,c)] if r>0 else None

# compatibility precomputation as dict for speed
def compat_h(p,q):
    return dh(R[p],R[q])<=TH
def compat_v(p,q):
    return dv(R[p],R[q])<=TH

import sys
sys.setrecursionlimit(10000)
found=[]

def propagate(dom, changed_list):
    # AC-3 style on domains
    pass

def dfs(i, dom, used):
    global nodes
    nodes+=1
    if nodes%100000==0: print("nodes",nodes,file=sys.stderr)
    if i==len(cells):
        found.append(list(sol))
        print("FOUND SOLUTION", flush=True)
        return True
    cell=cells[i]
    cands=[p for p in dom[i] if p[0] not in used]
    if len(cands)==0: return False
    # MRV? row-major fixed
    # sort by count of... keep order
    for p in cands:
        # check left/up already assigned (they are assigned if placed)
        ok=True
        li=neighbors_left(i); ui=neighbors_up(i)
        if li is not None and sol[li] is not None and not compat_h(sol[li],p): ok=False
        if ui is not None and sol[ui] is not None and not compat_v(sol[ui],p): ok=False
        if not ok: continue
        # forward check right & down domains (quick)
        ri=neighbors_h(i); di=neighbors_v(i)
        if ri is not None:
            if not any(compat_h(p,q) for q in dom[ri] if q[0]!=p[0] and q[0] not in used): continue
        if di is not None:
            if not any(compat_v(p,q) for q in dom[di] if q[0]!=p[0] and q[0] not in used): continue
        sol[i]=p; used.add(p[0])
        # build new domains for ri, di filtering
        if dfs(i+1, dom, used): return True
        used.remove(p[0]); sol[i]=None
    return False

# need to filter domains dynamically: implement as list of sets copied along recursion for ri/di? simpler: pass filtered dom list shallow-modified
# rewrite: use dom as list of lists; on placing p at i with right/down neighbors, replace their allowed lists for the recursion
def dfs2(i, dom, used):
    global nodes
    nodes+=1
    if i==len(cells):
        found.append(list(sol)); print("FOUND SOLUTION", flush=True); return True
    cands=[p for p in dom[i] if p[0] not in used]
    if not cands: return False
    for p in cands:
        li=neighbors_left(i); ui=neighbors_up(i)
        if li is not None and not compat_h(sol[li],p): continue
        if ui is not None and not compat_v(sol[ui],p): continue
        newdom=list(dom)
        ri=neighbors_h(i); di=neighbors_v(i)
        good=True
        if ri is not None:
            nd=[q for q in dom[ri] if q[0]!=p[0] and q[0] not in used and compat_h(p,q)]
            if not nd: good=False
            else: newdom[ri]=nd
        if good and di is not None:
            nd=[q for q in dom[di] if q[0]!=p[0] and q[0] not in used and compat_v(p,q)]
            if not nd: good=False
            else: newdom[di]=nd
        if not good: continue
        sol[i]=p; used.add(p[0])
        if dfs2(i+1, newdom, used): return True
        used.remove(p[0]); sol[i]=None
    return False

domlist=[sorted(dom[cells[i]]) for i in range(len(cells))]
print("start dfs")
r=dfs2(0, domlist, set())
print("result",r,"nodes",nodes,"nsol",len(found))
if found:
    s=found[0]
    out=[]
    for p in s:
        out.append(f"{p[0]}:{p[1]}")
    ans=",".join(out)
    print(ans)
    print("len",len(ans))
