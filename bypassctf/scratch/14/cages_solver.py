import re, json, numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_027.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])[0]['json']
N=j['size']; cages=j['cages']; givens=j['givens']
ncells=N*N
# var index c*N + d, d=0..N-1 -> digit d+1
nv=ncells*N
def vi(c,d): return c*N+d
rows=[]; blo=[]; bhi=[]
def addrow(coeffs, lo, hi):
    rows.append(coeffs); blo.append(lo); bhi.append(hi)
# each cell exactly one
for c in range(ncells):
    addrow([(vi(c,d),1) for d in range(N)],1,1)
# rows and cols digits once
for r_i in range(N):
    for d in range(N):
        addrow([(vi(r_i*N+cc,d),1) for cc in range(N)],1,1)
for cc in range(N):
    for d in range(N):
        addrow([(vi(r_i*N+cc,d),1) for r_i in range(N)],1,1)
# cages
for cg in cages:
    coeff=[]
    for c in cg['cells']:
        for d in range(N): coeff.append((vi(c,d),d+1))
    addrow(coeff, cg['sum'], cg['sum'])
# givens
for c,dg in givens:
    addrow([(vi(c,dg-1),1)],1,1)
A=lil_matrix((len(rows),nv))
for rr,coeff in enumerate(rows):
    for col,val in coeff: A[rr,col]=val
c=np.zeros(nv)
res=milp(c=c, constraints=LinearConstraint(A.tocsr(),np.array(blo),np.array(bhi)), integrality=np.ones(nv), bounds=Bounds(np.zeros(nv),np.ones(nv)), options={'time_limit':120})
print("status",res.status,res.message)
if res.x is None:
    print("no solution"); raise SystemExit
grid=[0]*ncells
for cc in range(ncells):
    for d in range(N):
        if res.x[vi(cc,d)]>0.5: grid[cc]=d+1
print("grid digits:", ''.join(map(str,grid)))
for r_i in range(N): print(''.join(map(str,grid[r_i*N:(r_i+1)*N])))
# verify
ok=True
for r_i in range(N):
    if sorted(grid[r_i*N:(r_i+1)*N])!=list(range(1,N+1)): ok=False
for cc in range(N):
    if sorted(grid[r_i*N+cc] for r_i in range(N))!=list(range(1,N+1)): ok=False
for cg in cages:
    if sum(grid[c] for c in cg['cells'])!=cg['sum']: ok=False; print("cage fail",cg)
for c,dg in givens:
    if grid[c]!=dg: ok=False
print("constraints ok",ok)
ans=''.join(map(str,grid))
open('cages_answer.txt','w').write(ans)
# uniqueness check via no-good cut using one-hot vars: sum_c x[c,grid[c]-1] <= ncells-1
row=[(vi(c,grid[c]-1),1) for c in range(ncells)]
rows2=rows+[row]; blo2=blo+[-np.inf]; bhi2=bhi+[ncells-1]
A2=lil_matrix((len(rows2),nv))
for rr,coeff in enumerate(rows2):
    for col,val in coeff: A2[rr,col]=val
res2=milp(c=c, constraints=LinearConstraint(A2.tocsr(),np.array(blo2),np.array(bhi2)), integrality=np.ones(nv), bounds=Bounds(np.zeros(nv),np.ones(nv)), options={'time_limit':120})
print("uniqueness second solve status",res2.status,res2.message,"x is None",res2.x is None)
if res2.x is not None:
    g2=[0]*ncells
    for cc in range(ncells):
        for d in range(N):
            if res2.x[vi(cc,d)]>0.5: g2[cc]=d+1
    print("ALT GRID exists:",''.join(map(str,g2)))
