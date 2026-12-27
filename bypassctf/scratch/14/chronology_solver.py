import re, json, numpy as np, zlib
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_035.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])[0]['json']
events=j['events']; prec=j['precedence']; groups=j['groups']; crc_target=j['order_crc32']
n=len(events); idx={e:i for i,e in enumerate(events)}
print("n",n,"prec",len(prec),"groups",len(groups),"crc",crc_target)
def vi(e,p): return e*n+p
nv=n*n
rows=[]; blo=[]; bhi=[]
def add(coeff,lo,hi): rows.append(coeff); blo.append(lo); bhi.append(hi)
for e in range(n): add([(vi(e,p),1) for p in range(n)],1,1)
for p in range(n): add([(vi(e,p),1) for e in range(n)],1,1)
for a,b in prec:
    ia=idx[a]; ib=idx[b]
    coeff=[(vi(ia,p),p) for p in range(n)]+[(vi(ib,p),-p) for p in range(n)]
    add(coeff,-np.inf,-1)
for g in groups:
    mem=g['members']; ranks={m:r+1 for r,m in enumerate(sorted(mem))}
    # verify all members events
    coeff=[]; wcoeff=[]
    for m in mem:
        e=idx[m]
        for p in range(n):
            coeff.append((vi(e,p),p)); wcoeff.append((vi(e,p),ranks[m]*p))
    add(coeff,g['slot_sum'],g['slot_sum'])
    add(wcoeff,g['weighted'],g['weighted'])
A=lil_matrix((len(rows),nv))
for rr,coeff in enumerate(rows):
    for i,v in coeff:
        if v: A[rr,i]=v
res=milp(c=np.zeros(nv), constraints=LinearConstraint(A.tocsr(),np.array(blo),np.array(bhi)), integrality=np.ones(nv), bounds=Bounds(np.zeros(nv),np.ones(nv)), options={'time_limit':120})
print("status",res.status,res.message,"fun",res.fun)
if res.x is None: raise SystemExit
order=[None]*n
for e in range(n):
    for p in range(n):
        if res.x[vi(e,p)]>0.5: order[p]=events[e]
print("order",order)
s=','.join(order)
c=zlib.crc32(s.encode())&0xffffffff
print("crc",c,"target",crc_target,"match",c==crc_target)
