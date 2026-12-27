import re, json, numpy as np, time
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_039.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])[0]['json']
n=11; sites=j['sites']; dist=j['distance']; place=j['placement']; inter=j['interaction']
# x index i*n+s
nx=n*n
wlist=[]; windex={}
for i in range(n):
    for jj in range(i+1,n):
        if inter[i][jj]==0: continue
        for a in range(n):
            for b in range(a+1,n):
                windex[(i,jj,a,b)]=nx+len(wlist); wlist.append((i,jj,a,b))
nv=nx+len(wlist)
print("nv",nv,"nw",len(wlist))
c=np.zeros(nv)
ub=np.ones(nv)
for i in range(n):
    for s in range(n):
        if place[i][s] is None:
            ub[i*n+s]=0
        else:
            c[i*n+s]=place[i][s]
for idx,(i,jj,a,b) in enumerate(wlist):
    c[nx+idx]=inter[i][jj]*dist[a][b]
# constraints
rows=[]; blo=[]; bhi=[]
for i in range(n):
    rows.append([(i*n+s,1) for s in range(n)]); blo.append(1); bhi.append(1)
for s in range(n):
    rows.append([(i*n+s,1) for i in range(n)]); blo.append(1); bhi.append(1)
for idx,(i,jj,a,b) in enumerate(wlist):
    wi=nx+idx
    # x_i,a + x_j,b - w <= 1
    rows.append([(i*n+a,1),(jj*n+b,1),(wi,-1)]); blo.append(-np.inf); bhi.append(1)
    rows.append([(i*n+b,1),(jj*n+a,1),(wi,-1)]); blo.append(-np.inf); bhi.append(1)
A=lil_matrix((len(rows),nv))
for rr,coeff in enumerate(rows):
    for col,val in coeff: A[rr,col]=val
print("constraints",len(rows),"building done",flush=True)
t0=time.time()
res=milp(c=c, constraints=LinearConstraint(A.tocsr(),np.array(blo),np.array(bhi)), integrality=np.ones(nv), bounds=Bounds(np.zeros(nv),ub), options={'time_limit':400,'mip_rel_gap':0})
print("status",res.status,res.message,"fun",res.fun,"elapsed",time.time()-t0)
if res.x is None: raise SystemExit
assign=[None]*n
for i in range(n):
    for s in range(n):
        if res.x[i*n+s]>0.5: assign[i]=s
print("assign",assign)
# independent cost
cost=sum(place[i][assign[i]] for i in range(n))
for i in range(n):
    for jj in range(i+1,n):
        cost+=inter[i][jj]*dist[assign[i]][assign[jj]]
print("cost",cost,"obj",round(res.fun))
# verify assignment valid
print("bijection",sorted(assign)==list(range(n)),"allowed",all(place[i][assign[i]] is not None for i in range(n)))
ans=','.join(map(str,assign))+'|'+str(cost)
print("ANSWER",ans)
open('qap_answer.txt','w').write(ans)
