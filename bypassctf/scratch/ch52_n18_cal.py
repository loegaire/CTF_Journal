import json, random, itertools, zlib
from fractions import Fraction

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note18.json'))
ev = {e["name"]: e["json"] for e in n["evidence"]}
cal = ev["impulse-calibration.json"]
ring = ev["shuffled-ring.json"]
trials = cal["trials"]
print("trials", len(trials), "faults", cal["faults"], "coef range", cal["coefficient_range"], "bias range", cal["bias_range"])

# unknown: c1..c8, bias ; c0=1
# equation: bias + sum_{i=1..8} c_i * stim[i] = reading - stim[0]
def eq_row(t):
    stim, rd = t
    return [stim[i] for i in range(1, 9)] + [1], rd - stim[0]

rows = [eq_row(t) for t in trials]

def solve9(sel):
    # solve 9x9 rational system
    A = [[Fraction(rows[k][0][j]) for j in range(9)] + [Fraction(rows[k][1])] for k in sel]
    n_ = 9
    for col in range(n_):
        piv = None
        for r in range(col, n_):
            if A[r][col] != 0:
                piv = r; break
        if piv is None:
            return None
        A[col], A[piv] = A[piv], A[col]
        pv = A[col][col]
        A[col] = [x / pv for x in A[col]]
        for r in range(n_):
            if r != col and A[r][col] != 0:
                f = A[r][col]
                A[r] = [A[r][c] - f * A[col][c] for c in range(n_ + 1)]
    sol = [A[r][n_] for r in range(n_)]
    return sol

best = None
random.seed(0)
lo, hi = cal["coefficient_range"]
blo, bhi = cal["bias_range"]
for attempt in range(300):
    sel = random.sample(range(len(trials)), 9)
    sol = solve9(sel)
    if sol is None:
        continue
    # integerity & bounds
    if any(x.denominator != 1 for x in sol):
        continue
    cs = [int(x) for x in sol[:8]]
    b = int(sol[8])
    if any(not (lo <= c <= hi) for c in cs) or not (blo <= b <= bhi):
        continue
    coef = [1] + cs
    inl = 0
    for stim, rd in trials:
        pred = b + sum(coef[i] * stim[i] for i in range(9))
        if pred == rd:
            inl += 1
    if best is None or inl > best[0]:
        best = (inl, coef, b)
        print("inliers", inl, "coef", coef, "bias", b)
    if inl >= len(trials) - cal["faults"]:
        break

print("BEST:", best)
inl, coef, bias = best
print("good trials:", inl, "of", len(trials))
json.dump({"coef": coef, "bias": bias}, open('/home/thinh/ctf/bypassctf/scratch/ch52_n18_model.json', 'w'))
