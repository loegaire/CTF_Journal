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
def edges(a): return [a[0,1:23], a[1:23,23], a[23,22:0:-1], a[22:0:-1,0]]
def dark(e): return int(e.max())<=6
def allowed(tile,k,r,c):
    E=edges(rot(imgs[tile],k)); out=[r==0,c==N-1,r==N-1,c==0]
    return all((dark(E[s]) if out[s] else not dark(E[s])) for s in range(4))
placements=[(n,k) for n in names for k in range(4)]
dom={}
for r in range(N):
    for c in range(N):
        dom[(r,c)]=set(p for p in placements if allowed(p[0],p[1],r,c))
dom[(0,0)]={p for p in dom[(0,0)] if p[0]==anchor}
R={(n,k):rot(imgs[n],k) for n,k in placements}
def dh(A,B): return int(np.abs(A[1:23,23,:]-B[1:23,0,:]).sum())
def dv(A,B): return int(np.abs(A[23,1:23,:]-B[0,1:23,:]).sum())
def ch(p,q): return dh(R[p],R[q])<=TH
def cv(p,q): return dv(R[p],R[q])<=TH
cells=[(r,c) for r in range(N) for c in range(N)]
idx={c:i for i,c in enumerate(cells)}
def nh(i): r,c=cells[i]; return idx[(r,c+1)] if c+1<N else None
def nv(i): r,c=cells[i]; return idx[(r+1,c)] if r+1<N else None
def nl(i): r,c=cells[i]; return idx[(r,c-1)] if c>0 else None
def nu(i): r,c=cells[i]; return idx[(r-1,c)] if r>0 else None
sol=[None]*len(cells); sols=[]; nodes=0
# enumerate all solutions up to limit
LIMIT=10
def dfs(i, doms, used):
    global nodes
    nodes+=1
    if i==len(cells):
        sols.append(list(sol)); return len(sols)>=LIMIT
    cands=[p for p in doms[i] if p[0] not in used]
    for p in cands:
        li=nl(i); ui=nu(i)
        if li is not None and not ch(sol[li],p): continue
        if ui is not None and not cv(sol[ui],p): continue
        nd=list(doms); good=True
        ri=nh(i); di=nv(i)
        if ri is not None:
            f=[q for q in doms[ri] if q[0]!=p[0] and q[0] not in used and ch(p,q)]
            if not f: good=False
            else: nd[ri]=f
        if good and di is not None:
            f=[q for q in doms[di] if q[0]!=p[0] and q[0] not in used and cv(p,q)]
            if not f: good=False
            else: nd[di]=f
        if not good: continue
        sol[i]=p; used.add(p[0])
        stop=dfs(i+1, nd, used)
        used.remove(p[0]); sol[i]=None
        if stop: return True
    return False
domlist=[sorted(dom[cells[i]]) for i in range(len(cells))]
dfs(0, domlist, set())
print("nsol found (limit %d):"%LIMIT, len(sols), "nodes", nodes)
print("first sol total distance:", sum(dh(R[sols[0][i]],R[sols[0][i+1]]) for i in range(48) if cells[i][1]<N-1))
for si,s in enumerate(sols[:5]):
    print(si, s[0], s[1], s[2], "...")
