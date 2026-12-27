import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import sys; sys.path.insert(0, "/home/thinh/.local/lib/python3.14/site-packages")
import json
from z3 import *
from chainlib import parse_record
plain=open('chunk2_plain.bin','rb').read()
title,arts=parse_record(2,plain)
obs=arts[0]['obs'][0]['json']
N=obs['size']; rows=obs['rows']; cols=obs['columns']; quads=obs['quadrants']; diags=obs['diagonals']
print("N",N,"quadrants",quads,"diags",diags)
print("null counts rows:", [sum(1 for r in rows[i]['runs'] if r is None) for i in range(N)])
print("null counts cols:", [sum(1 for r in cols[i]['runs'] if r is None) for i in range(N)])
# sanity: totals
for i,r in enumerate(rows):
    known=sum(x for x in r['runs'] if x is not None); nnull=sum(1 for x in r['runs'] if x is None)
    if nnull==0 and known!=r['total']: print("row total mismatch",i,known,r['total'])
for j,c in enumerate(cols):
    known=sum(x for x in c['runs'] if x is not None); nnull=sum(1 for x in c['runs'] if x is None)
    if nnull==0 and known!=c['total']: print("col total mismatch",j,known,c['total'])
print("row totals sum", sum(r['total'] for r in rows), "col totals sum", sum(c['total'] for c in cols), "quad sum", sum(quads))

X=[[Bool(f"x_{r}_{c}") for c in range(N)] for r in range(N)]
s=Solver()

def add_line_constraint(cells, spec):
    runs=spec['runs']; total=spec['total']; L=len(cells)
    k=len(runs)
    # start positions
    svar=[Int(f"s_{id(spec)}_{i}") for i in range(k)]
    lvar=[]
    for i,r in enumerate(runs):
        if r is None: lvar.append(Int(f"l_{id(spec)}_{i}"))
        else: lvar.append(r)
    # bounds
    for i in range(k):
        s.add(svar[i] >= 0)
        if isinstance(lvar[i], ArithRef):
            s.add(lvar[i] >= 1)
        # end <= L
        s.add(svar[i] + lvar[i] <= L)
    for i in range(k-1):
        s.add(svar[i] + lvar[i] + 1 <= svar[i+1])  # gap >=1
    # unknown sum = total - known
    unk=[lvar[i] for i in range(k) if isinstance(lvar[i], ArithRef)]
    known=total-sum(r for r in runs if r is not None)
    if unk:
        s.add(Sum(unk) == known)
    else:
        s.add(known == 0)
    # cell coverage
    for j,cell in enumerate(cells):
        terms=[And(svar[i] <= j, j < svar[i] + lvar[i]) for i in range(k)]
        s.add(cell == Or(terms) if terms else False)

for r in range(N): add_line_constraint(X[r], rows[r])
for c in range(N): add_line_constraint([X[r][c] for r in range(N)], cols[c])
# quadrant counts: TL rows 0..11 cols 0..11, TR cols 12..23, BL rows 12..23, BR
half=N//2
s.add(Sum([If(X[r][c],1,0) for r in range(half) for c in range(half)]) == quads[0])
s.add(Sum([If(X[r][c],1,0) for r in range(half) for c in range(half,N)]) == quads[1])
s.add(Sum([If(X[r][c],1,0) for r in range(half,N) for c in range(half)]) == quads[2])
s.add(Sum([If(X[r][c],1,0) for r in range(half,N) for c in range(half,N)]) == quads[3])
s.add(Sum([If(X[i][i],1,0) for i in range(N)]) == diags[0])
s.add(Sum([If(X[i][N-1-i],1,0) for i in range(N)]) == diags[1])
print("checking...")
print(s.check())
m=s.model()
grid=[[1 if is_true(m.evaluate(X[r][c])) else 0 for c in range(N)] for r in range(N)]
ans=''.join(str(grid[r][c]) for r in range(N) for c in range(N))
print(ans[:100], len(ans))
open('p2b_nonogram_ans.txt','w').write(ans)
for r in range(N):
    print(''.join('#' if grid[r][c] else '.' for c in range(N)))
