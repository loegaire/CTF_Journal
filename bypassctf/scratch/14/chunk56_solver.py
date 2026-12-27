import re,json,itertools,numpy as np
from collections import Counter
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_056.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
# ---------------- Anonymous Scans ----------------
obj=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
clouds=obj[0]['json']; G=[tuple(p) for p in clouds['global']]; Gset=set(G)
print("global",len(G),"unique",len(Gset),"scans",len(clouds['scans']),"matching",clouds['matching_points'])
signed_perms=[]
for perm in itertools.permutations(range(3)):
    for signs in itertools.product((1,-1),repeat=3):
        signed_perms.append((perm,signs))
print("signed perms",len(signed_perms))
parts=[]
for sc in sorted(clouds['scans'],key=lambda s:s['id']):
    sid=sc['id']; L=[tuple(p) for p in sc['points']]; Lset=set(L)
    best=None
    for perm,signs in signed_perms:
        # vote translations
        votes=Counter()
        for l in Lset:
            ml=(signs[0]*l[perm[0]], signs[1]*l[perm[1]], signs[2]*l[perm[2]])
            for g in G:
                t=(g[0]-ml[0],g[1]-ml[1],g[2]-ml[2])
                votes[t]+=1
        # top candidates
        for t,v in votes.most_common(3):
            # count exact matches of local points into global
            cnt=0
            for l in Lset:
                gg=(signs[0]*l[perm[0]]+t[0], signs[1]*l[perm[1]]+t[1], signs[2]*l[perm[2]]+t[2])
                if gg in Gset: cnt+=1
            cand=(cnt,perm,signs,t)
            if best is None or cand[0]>best[0]:
                best=cand
    print("scan",sid,"best",best)
    assert best[0]==clouds['matching_points'], best
    cnt,perm,signs,t=best
    nums=list(perm)+list(signs)+list(t)
    parts.append(f"{sid}:"+",".join(map(str,nums)))
ans0=';'.join(parts)
print("ANS0",ans0)
open('scans56_answer.txt','w').write(ans0)
# ---------------- Cipher Cages ----------------
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix
obj1=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])
j=obj1[0]['json']; N=j['size']; cages=j['cages']; givens=j['givens']; ncells=N*N
nv=ncells*N
def vi(c,d): return c*N+d
rows=[]; blo=[]; bhi=[]
def addrow(coeffs,lo,hi): rows.append(coeffs); blo.append(lo); bhi.append(hi)
for c in range(ncells): addrow([(vi(c,d),1) for d in range(N)],1,1)
for r_i in range(N):
    for d in range(N): addrow([(vi(r_i*N+cc,d),1) for cc in range(N)],1,1)
for cc in range(N):
    for d in range(N): addrow([(vi(r_i*N+cc,d),1) for r_i in range(N)],1,1)
for cg in cages:
    coeff=[]
    for c in cg['cells']:
        for d in range(N): coeff.append((vi(c,d),d+1))
    addrow(coeff,cg['sum'],cg['sum'])
for c,dg in givens: addrow([(vi(c,dg-1),1)],1,1)
A=lil_matrix((len(rows),nv))
for rr,coeff in enumerate(rows):
    for col,val in coeff: A[rr,col]=val
c=np.zeros(nv)
res=milp(c=c,constraints=LinearConstraint(A.tocsr(),np.array(blo),np.array(bhi)),integrality=np.ones(nv),bounds=Bounds(np.zeros(nv),np.ones(nv)),options={'time_limit':180})
print("cages status",res.status,res.message)
grid=[0]*ncells
for cc in range(ncells):
    for d in range(N):
        if res.x[vi(cc,d)]>0.5: grid[cc]=d+1
print("grid",''.join(map(str,grid)))
for r_i in range(N): print(''.join(map(str,grid[r_i*N:(r_i+1)*N])))
ok=True
for r_i in range(N):
    if sorted(grid[r_i*N:(r_i+1)*N])!=list(range(1,N+1)): ok=False
for cc in range(N):
    if sorted(grid[r_i*N+cc] for r_i in range(N))!=list(range(1,N+1)): ok=False
for cg in cages:
    if sum(grid[cc] for cc in cg['cells'])!=cg['sum']: ok=False; print("cage fail",cg)
for cc,dg in givens:
    if grid[cc]!=dg: ok=False
print("constraints ok",ok)
ans1=''.join(map(str,grid))
open('cages56_answer.txt','w').write(ans1)
# uniqueness no-good
row=[(vi(cc,grid[cc]-1),1) for cc in range(ncells)]
rows2=rows+[row]; blo2=blo+[-np.inf]; bhi2=bhi+[ncells-1]
A2=lil_matrix((len(rows2),nv))
for rr,coeff in enumerate(rows2):
    for col,val in coeff: A2[rr,col]=val
res2=milp(c=c,constraints=LinearConstraint(A2.tocsr(),np.array(blo2),np.array(bhi2)),integrality=np.ones(nv),bounds=Bounds(np.zeros(nv),np.ones(nv)),options={'time_limit':180})
print("unique check status",res2.status,res2.message,"second solution?",res2.x is not None)
