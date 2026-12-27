import sys, json, collections
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
from z3 import *
prev=open('seq53_echoes_answer.txt').read().strip()+"\n"+open('seq53_residue_answer.txt').read().strip()
blocks=chain.get_seq(54,prev)
fd={n:d for n,d in blocks[0][1]}
pj=json.loads(fd['projection.json'])
W=pj['width']; H=pj['height']; MC=pj['max_cell']; RT=pj['row_totals']; CT=pj['column_totals']
meas=pj['measurements']; F=pj['faults']
print(W,H,MC,"F",F,"nmeas",len(meas))
x=[[Int(f"x_{i}_{j}") for j in range(W)] for i in range(H)]
s=Solver()
for i in range(H):
    for j in range(W): s.add(x[i][j]>=0, x[i][j]<=MC)
for i in range(H): s.add(Sum([x[i][j] for j in range(W)])==RT[i])
for j in range(W): s.add(Sum([x[i][j] for i in range(H)])==CT[j])
viol=[]
for m in meas:
    mask=m['mask']; rd=m['reading']
    dot=Sum([mask[k]*x[k//W][k%W] for k in range(H*W)])
    viol.append(If(dot==rd, 0, 1))
V=Sum(viol)
s.add(V<=F)
# optimize via multiple solves: first find min V
best=None
for k in range(0,F+1):
    s.push()
    s.add(V<=k)
    if s.check()==sat:
        best=k; s.pop(); break
    s.pop()
print("min violations:",best)
# enumerate solutions with V<=best (cap 10)
sols=[]
s.push(); s.add(V<=best)
cnt=0
while cnt<10 and s.check()==sat:
    md=s.model()
    g=[[md.evaluate(x[i][j]).as_long() for j in range(W)] for i in range(H)]
    sols.append(g)
    s.add(Or([x[i][j]!=g[i][j] for i in range(H) for j in range(W)]))
    cnt+=1
s.pop()
print("num grids found (cap10):",len(sols))
for g in sols[:3]:
    print("grid:")
    for row in g: print("  ",row)
    digs="".join(str(c) for row in g for c in row)
    bad=[]
    for m in meas:
        mask=m['mask']; rd=m['reading']
        val=sum(mask[k]*g[k//W][k%W] for k in range(H*W))
        if val!=rd: bad.append(m['id'])
    print("digits:",digs)
    print("damaged:",sorted(bad), "count",len(bad))
    ans=digs+"|"+",".join(sorted(bad))
    print("ANSWER:",ans)
    open('seq54_projcalc_answer.txt','w').write(ans+"\n")
