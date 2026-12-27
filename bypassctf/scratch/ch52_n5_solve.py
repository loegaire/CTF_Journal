import json
from z3 import *

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note5.json'))
print("DESC:", n["description"][:300])
g = n["evidence"][0]["json"]
S = g["size"]
print("cages:", json.dumps(g["cages"])[:500])
print("givens:", json.dumps(g["givens"])[:400])

x = [[Int(f"x_{i}_{j}") for j in range(S)] for i in range(S)]
s = Solver()
for i in range(S):
    for j in range(S):
        s.add(x[i][j] >= 1, x[i][j] <= S)
    s.add(Distinct(x[i]))
for j in range(S):
    s.add(Distinct([x[i][j] for i in range(S)]))
for cg in g["cages"]:
    cells = cg["cells"] if isinstance(cg, dict) else cg[0]
    tot = cg["sum"] if isinstance(cg, dict) else cg[1]
    s.add(Sum([x[c // S][c % S] for c in cells]) == tot)
for gv in g["givens"]:
    if isinstance(gv, dict):
        c = gv.get("cell", gv.get("index")); v = gv.get("digit", gv.get("value"))
    else:
        c, v = gv
    s.add(x[c // S][c % S] == v)
print(s.check())
m = s.model()
grid = [[m.evaluate(x[i][j]).as_long() for j in range(S)] for i in range(S)]
ans = "".join(str(grid[i][j]) for i in range(S) for j in range(S))
print(ans)
for i in range(S):
    print(" ".join(str(v) for v in grid[i]))
open('/home/thinh/ctf/bypassctf/scratch/ch52_n5_answer.txt', 'w').write(ans)
# uniqueness
s.add(Or([x[i][j] != grid[i][j] for i in range(S) for j in range(S)]))
print("second:", s.check())
