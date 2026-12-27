import os, sys, numpy as np, itertools, time
sys.path.insert(0,'scratch/54/page4')
from analyze import tiles, orient, is_dark, dist, TH, names
tids=sorted(tiles.keys())
# precompute compat for right and down: (tid,k) -> set of (tid2,k2)
keys=[(t,k) for t in tids for k in range(4)]
compat_right={}; compat_down={}
for a in keys:
    ea=orient[a]
    cr=set(); cd=set()
    for b in keys:
        if b[0]==a[0]: continue
        eb=orient[b]
        if not is_dark(ea[1]) and not is_dark(eb[3]) and dist(ea[1],eb[3])<=TH: cr.add(b)
        if not is_dark(ea[2]) and not is_dark(eb[0]) and dist(ea[2],eb[0])<=TH: cd.add(b)
    compat_right[a]=cr; compat_down[a]=cd
# domains per cell
N=7
def cell_domain(r,c):
    dom=[]
    for a in keys:
        es=orient[a]
        ok=True
        # sides: 0 top,1 right,2 bottom,3 left. exterior vs interior
        for s in range(4):
            exterior = (s==0 and r==0) or (s==1 and c==N-1) or (s==2 and r==N-1) or (s==3 and c==0)
            if exterior and not is_dark(es[s]): ok=False;break
            if (not exterior) and is_dark(es[s]): ok=False;break
        if ok: dom.append(a)
    return dom
domains={}
for r in range(N):
    for c in range(N):
        domains[(r,c)]=cell_domain(r,c)
# anchor
anchor=('LV93HWJS',0)
domains[(0,0)]=[anchor]
print("domain sizes:")
for r in range(N):
    print([len(domains[(r,c)]) for c in range(N)])
print("total domain sizes", sum(len(v) for v in domains.values()))

# propagation: domains dict of cell->set; assign cell; used tiles set externally
def propagate(doms, assigned, used):
    # iterate until fixpoint
    changed=True
    while changed:
        changed=False
        # singleton assignment -> remove tile elsewhere & restrict neighbors
        for cell in list(doms.keys()):
            if cell in assigned: continue
            dom=doms[cell]
            if not dom: return False
            if len(dom)==1:
                a=next(iter(dom))
                # tile unique: remove other orientations of same tile from all other unassigned cells
                t=a[0]
                for other,d in doms.items():
                    if other==cell or other in assigned: continue
                    nd={x for x in d if x[0]!=t}
                    if len(nd)!=len(d):
                        doms[other]=nd; changed=True
                        if not nd: return False
                # neighbor restrictions
                r,c=cell
                for (dr,dc,comp) in [(0,1,compat_right),(-1,0,None)]:
                    pass
                if c+1<N and (r,c+1) in doms and (r,c+1) not in assigned:
                    nd={x for x in doms[(r,c+1)] if x in compat_right[a]}
                    if len(nd)!=len(doms[(r,c+1)]):
                        doms[(r,c+1)]=nd; changed=True
                        if not nd: return False
                if c-1>=0 and (r,c-1) in doms and (r,c-1) not in assigned:
                    # left neighbor b must have a in compat_right[b]
                    nd={x for x in doms[(r,c-1)] if a in compat_right[x]}
                    if len(nd)!=len(doms[(r,c-1)]):
                        doms[(r,c-1)]=nd; changed=True
                        if not nd: return False
                if r+1<N and (r+1,c) in doms and (r+1,c) not in assigned:
                    nd={x for x in doms[(r+1,c)] if x in compat_down[a]}
                    if len(nd)!=len(doms[(r+1,c)]):
                        doms[(r+1,c)]=nd; changed=True
                        if not nd: return False
                if r-1>=0 and (r-1,c) in doms and (r-1,c) not in assigned:
                    nd={x for x in doms[(r-1,c)] if a in compat_down[x]}
                    if len(nd)!=len(doms[(r-1,c)]):
                        doms[(r-1,c)]=nd; changed=True
                        if not nd: return False
    return True

solutions=[]
nodes=0
start=time.time()
def search(assigned, doms, used):
    global nodes
    nodes+=1
    if nodes%2000==0:
        print("nodes",nodes,"assigned",len(assigned),"elapsed",round(time.time()-start,1), file=sys.stderr)
    if len(assigned)==N*N:
        solutions.append(dict(assigned)); print("FOUND SOLUTION",len(solutions), file=sys.stderr); return True
    # choose unassigned cell with min domain
    un=[(cell,d) for cell,d in doms.items() if cell not in assigned]
    if not un: return False
    cell,dom=min(un,key=lambda kv:len(kv[1]))
    for a in sorted(dom):
        if a[0] in used: continue
        ndoms={k:set(v) for k,v in doms.items()}
        ndoms[cell]={a}
        nass=dict(assigned); nass[cell]=a
        nused=set(used); nused.add(a[0])
        if propagate(ndoms,nass,nused):
            if search(nass,ndoms,nused): 
                pass
    return False

# pre-propagate
d0={k:set(v) for k,v in domains.items()}
a0={(0,0):anchor}
if propagate(d0,a0,{'LV93HWJS'}):
    search(a0,d0,{'LV93HWJS'})
print("nodes",nodes,"solutions",len(solutions),"time",time.time()-start, file=sys.stderr)
print("SOLUTIONS",len(solutions))
for si,sol in enumerate(solutions[:5]):
    ans=[]
    for r in range(N):
        for c in range(N):
            t,k=sol[(r,c)]
            ans.append(f"{t}:{k}")
    print("ANSWER",si,",".join(ans))
    open(f'scratch/54/page4_answer_{si}.txt','w').write(",".join(ans))
