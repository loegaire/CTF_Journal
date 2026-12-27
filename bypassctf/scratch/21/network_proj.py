import sys, json, collections
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
import numpy as np
prev=open('/home/thinh/ctf/bypassctf/scratch/21/seq26_projection_answer.txt').read().strip()+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq26_notices_answer.txt').read().strip()
blocks=chain.get_seq(27,prev)
rec,files=blocks[1]; fd={n:d for n,d in files}
net=json.loads(fd['network.json'])
nodes=net['nodes']; cal=net['label_calibration']; tests=net['probe_tests']; mcp=net['max_corrupt_per_channel']
N=len(nodes)
perm=[8,0,22,4,10,15,11,3,5,17,23,1,20,21,14,24,2,18,6,9,13,12,16,7,19]
inv=[0]*N
for j,k in enumerate(perm): inv[k]=j
probes=np.array([t['probe'] for t in tests],dtype=float)  # (75,25)
measured=np.array([t['measured'] for t in tests],dtype=float)
# canonical outputs: c[:,k] = measured[:,inv[k]]
canon=measured[:,inv]
print("probes shape",probes.shape,"canon shape",canon.shape)
rng=np.random.default_rng(2024)
A=np.zeros((N,N),dtype=int)
info=[]
for v in range(N):
    idx=[u for u in range(N) if u!=v]
    M=probes[:,idx]; rhs=canon[:,v]
    found=collections.Counter()
    best=None
    for trial in range(6000):
        rows=rng.choice(len(tests), size=24, replace=False)
        sub=M[rows]
        if abs(np.linalg.det(sub))<1e-6: continue
        try: x=np.linalg.solve(sub, rhs[rows])
        except np.linalg.LinAlgError: continue
        xr=np.rint(x)
        if np.max(np.abs(x-xr))>1e-5: continue
        if xr.min()<-0.5 or xr.max()>1.5: continue
        if not np.all((np.abs(xr-0.5)<1e-5)|(np.abs(xr)<1e-5)|(np.abs(xr-1)<1e-5)): continue
        xb=(xr>0.5).astype(float)
        pred=M@xb
        inl=int(np.sum(np.abs(pred-rhs)<1e-6))
        if best is None or inl>best[0]: best=(inl, tuple(map(int,xb)))
        if inl>=len(tests)-mcp:
            found[tuple(map(int,xb))]+=1
            if sum(found.values())>=30: break
    if best is None:
        print("channel",v,"NO CANDIDATE"); continue
    inl,xb=best
    # choose the consensus if exists
    if found:
        sol=found.most_common(1)[0][0]
        inl=int(np.sum(np.abs(M@np.array(sol)-rhs)<1e-6))
    else:
        sol=xb
    row=np.zeros(N,dtype=int)
    for k,u in enumerate(idx): row[u]=sol[k]
    A[v]=row
    info.append((v,inl,len(found), [u for u in range(N) if row[u]]))
    print("channel",v,"inliers",inl,"/",len(tests),"solutions found",len(found),"deg",int(row.sum()))
# symmetry check
sym=np.array_equal(A,A.T)
print("symmetric:",sym)
if not sym:
    diffs=[(i,j) for i in range(N) for j in range(N) if A[i,j]!=A[j,i]]
    print("asym diffs:",diffs[:20], "count",len(diffs))
print("diag zero:",np.all(np.diag(A)==0))
# print edges
edges=[]
for i in range(N):
    for j in range(i+1,N):
        if A[i,j]==1: edges.append((i,j))
print("num edges:",len(edges))
print("degrees:",[int(A[i].sum()) for i in range(N)])
# build canonical answer: edges as Vxx>Vyy smaller first, sorted, comma-separated, | perm indices
estr=[f"{nodes[i]}>{nodes[j]}" for i,j in edges]
estr_sorted=sorted(estr)
ans=",".join(estr_sorted)+"|"+",".join(map(str,perm))
print("ANSWER len",len(ans))
print(ans)
open('/home/thinh/ctf/bypassctf/scratch/21/seq27_network_answer.txt','w').write(ans)
