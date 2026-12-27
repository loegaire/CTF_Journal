import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import sys; sys.path.insert(0, "/home/thinh/.local/lib/python3.14/site-packages")
# reuse model construction from p2b_nonogram but add blocking clause after first model
src=open('p2b_nonogram.py').read()
src=src.split("print(\"checking...\")")[0]
exec(src)
from z3 import *
print("check1", s.check())
m1=s.model()
grid1=[[1 if is_true(m1.evaluate(X[r][c])) else 0 for c in range(N)] for r in range(N)]
# block
s.add(Or([X[r][c] != bool(grid1[r][c]) for r in range(N) for c in range(N)]))
print("check2 (should be unsat if unique)", s.check())
