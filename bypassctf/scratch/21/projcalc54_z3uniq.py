import sys, json
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
from z3 import *
prev=open('seq53_echoes_answer.txt').read().strip()+"\n"+open('seq53_residue_answer.txt').read().strip()
blocks=chain.get_seq(54,prev)
fd={n:d for n,d in blocks[0][1]}
pj=json.loads(fd['projection.json'])
W=6;H=6;RT=pj['row_totals'];CT=pj['column_totals'];meas=pj['measurements']
g=[int(c) for c in "001001133110210323102001221001303311"]
x=[[Int(f"x_{i}_{j}") for j in range(W)] for i in range(H)]
s=Solver(); s.set("timeout",180000)
for i in range(H):
    for j in range(W): s.add(x[i][j]>=0, x[i][j]<=3)
for i in range(H): s.add(Sum([x[i][j] for j in range(W)])==RT[i])
for j in range(W): s.add(Sum([x[i][j] for i in range(H)])==CT[j])
viol=[]
for m in meas:
    mask=m['mask']; rd=m['reading']
    dot=Sum([mask[k]*x[k//W][k%W] for k in range(36)])
    viol.append(If(dot==rd,0,1))
s.add(Sum(viol)<=7)
for i in range(H):
    for j in range(W):
        s.add(x[i][j]==g[i*W+j])  # first check sat with g (sanity)
print("with g fixed:",s.check())
s.reset()
s.set("timeout",180000)
for i in range(H):
    for j in range(W): s.add(x[i][j]>=0, x[i][j]<=3)
for i in range(H): s.add(Sum([x[i][j] for j in range(W)])==RT[i])
for j in range(W): s.add(Sum([x[i][j] for i in range(H)])==CT[j])
viol=[]
for m in meas:
    mask=m['mask']; rd=m['reading']
    dot=Sum([mask[k]*x[k//W][k%W] for k in range(36)])
    viol.append(If(dot==rd,0,1))
s.add(Sum(viol)<=7)
s.add(Or([x[i][j]!=g[i*W+j] for i in range(H) for j in range(W)]))
r=s.check()
print("with g excluded:",r)
if r==sat:
    md=s.model()
    gg=[[md.evaluate(x[i][j]).as_long() for j in range(W)] for i in range(H)]
    print("alt grid:",gg)
    bad=[m['id'] for m in meas if sum(m['mask'][k]*gg[k//W][k%W] for k in range(36))!=m['reading']]
    print("alt bad:",bad)
