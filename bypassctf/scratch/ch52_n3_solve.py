import json
from z3 import *

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note3.json'))
g = n["evidence"][0]["json"]
S = g["size"]
print("size", S)

sol = Solver()
cell = [[Bool(f"c_{i}_{j}") for j in range(S)] for i in range(S)]

def encode_line(prefix, runs, cells, n_):
    """runs: list with ints or None; cells: list of Bool of length n_"""
    rvars = []
    for i, r in enumerate(runs):
        if r is None:
            v = Int(f"{prefix}_r{i}")
            sol.add(v >= 1, v <= n_)
            rvars.append(v)
        else:
            rvars.append(r)
    k = len(rvars)
    svars = [Int(f"{prefix}_s{i}") for i in range(k)]
    sol.add(svars[0] >= 0)
    for i in range(k):
        sol.add(svars[i] >= 0)
        sol.add(svars[i] + rvars[i] <= n_)
    for i in range(k - 1):
        sol.add(svars[i + 1] >= svars[i] + rvars[i] + 1)
    for c in range(n_):
        conds = []
        for i in range(k):
            conds.append(And(svars[i] <= c, c < svars[i] + rvars[i]))
        sol.add(cells[c] == Or(*conds))
    unk = [r for r in rvars if isinstance(r, ArithRef)]
    tot = sum(r for r in runs if r is not None) + (Sum(unk) if unk else 0)
    sol.add(Sum([If(x, 1, 0) for x in cells]) == tot)

for i in range(S):
    encode_line(f"row{i}", g["rows"][i]["runs"], cell[i], S)
for j in range(S):
    encode_line(f"col{j}", g["columns"][j]["runs"], [cell[i][j] for i in range(S)], S)

# quadrants
half = S // 2
quads = [((0, half), (0, half)), ((0, half), (half, S)), ((half, S), (0, half)), ((half, S), (half, S))]
for q, (rr, cc) in enumerate(quads):
    sol.add(Sum([If(cell[i][j], 1, 0) for i in range(*rr) for j in range(*cc)]) == g["quadrants"][q])
# diagonals
sol.add(Sum([If(cell[i][i], 1, 0) for i in range(S)]) == g["diagonals"][0])
sol.add(Sum([If(cell[i][S - 1 - i], 1, 0) for i in range(S)]) == g["diagonals"][1])

print("checking...")
r = sol.check()
print(r)
if r == sat:
    m = sol.model()
    board = [[1 if is_true(m.eval(cell[i][j])) else 0 for j in range(S)] for i in range(S)]
    bits = "".join(str(board[i][j]) for i in range(S) for j in range(S))
    print("bits len", len(bits))
    for i in range(S):
        print("".join("#" if board[i][j] else "." for j in range(S)))
    open('/home/thinh/ctf/bypassctf/scratch/ch52_n3_answer.txt', 'w').write(bits)
    # uniqueness check
    sol.add(Or([cell[i][j] != bool(board[i][j]) for i in range(S) for j in range(S)]))
    print("second solution?:", sol.check())
