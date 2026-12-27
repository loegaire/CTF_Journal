import sys, json, hashlib
from math import isqrt
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 32, '\n'.join(state['31']).encode(), b'PI'))

# ---------- record 0: Single-Pass Itinerary ----------
it = json.loads(cs[0][1]['itinerary.json'])
costs = it['costs']; prec = it['precedence']; n = len(costs)
pred = [0]*n
for a, b in prec: pred[b] |= 1 << a
INF = 10**18
N = 1 << n
dp = [[INF]*n for _ in range(N)]
par = [[-1]*n for _ in range(N)]
dp[1][0] = 0
full = N - 1
for mask in range(N):
    if not (mask & 1): continue
    row = dp[mask]
    for last in range(n):
        c = row[last]
        if c == INF: continue
        for v in range(n):
            if mask >> v & 1: continue
            w = costs[last][v]
            if w is None: continue
            if pred[v] & ~mask: continue
            if v == n-1 and (mask | (1 << v)) != full: continue
            nm = mask | (1 << v)
            if c + w < dp[nm][v]:
                dp[nm][v] = c + w; par[nm][v] = last
# tie-break lexicographically smallest path among min cost
best = dp[full][n-1]
# reconstruct candidate paths via DP on (mask,last) with lexicographic tie-break
# do forward DP storing best path tuples
paths = {}
# simpler: DFS with memo for minimal cost then greedy lexicographic reconstruction
import functools
@functools.lru_cache(maxsize=None)
def mint(mask, last):
    if mask == full: return 0 if last == n-1 else INF
    best = INF
    for v in range(n):
        if mask >> v & 1: continue
        w = costs[last][v]
        if w is None: continue
        if pred[v] & ~mask: continue
        if v == n-1 and (mask | (1 << v)) != full: continue
        r = mint(mask | (1 << v), v)
        if r < INF and w + r < best: best = w + r
    return best
tot = mint(1, 0)
# reconstruct lexicographically smallest: at each step pick smallest v with w+mint == remaining
seq = [0]; mask = 1; last = 0; rem = tot
while mask != full:
    for v in range(n):
        if mask >> v & 1: continue
        w = costs[last][v]
        if w is None: continue
        if pred[v] & ~mask: continue
        if v == n-1 and (mask | (1 << v)) != full: continue
        if w + mint(mask | (1 << v), v) == rem:
            seq.append(v); mask |= 1 << v; last = v; rem -= w; break
ans0 = f"{tot}|{','.join(map(str, seq))}"
print('ans0:', ans0, 'cost', tot, 'seq', seq)

# ---------- record 1: Drifted Public Clocks ----------
ob = json.loads(cs[1][1]['observations.json'])
tp = ob['tie_points']; targets = ob['targets']
from collections import defaultdict
bych = defaultdict(list)
for ch, x, y in tp: bych[ch].append((x, y))
print('channels', {k: len(v) for k, v in bych.items()})

def fit3(pts):
    (x1, y1), (x2, y2), (x3, y3) = pts
    # solve a x^2 + b x + c = y exactly via determinants
    # Vandermonde
    import fractions
    F = fractions.Fraction
    A = [[F(x1*x1), F(x1), F(1), F(y1)],
         [F(x2*x2), F(x2), F(1), F(y2)],
         [F(x3*x3), F(x3), F(1), F(y3)]]
    # Gaussian elimination
    for col in range(3):
        piv = None
        for r in range(col, 3):
            if A[r][col] != 0: piv = r; break
        if piv is None: return None
        A[col], A[piv] = A[piv], A[col]
        pv = A[col][col]
        for j in range(col, 4): A[col][j] /= pv
        for r in range(3):
            if r != col and A[r][col] != 0:
                f = A[r][col]
                for j in range(col, 4): A[r][j] -= f * A[col][j]
    a, b, c = A[0][3], A[1][3], A[2][3]
    if a.denominator != 1 or b.denominator != 1 or c.denominator != 1: return None
    return int(a), int(b), int(c)

quads = {}
for ch, pts in bych.items():
    m = len(pts); best = None
    import itertools
    for tri in itertools.combinations(range(m), 3):
        f = fit3([pts[i] for i in tri])
        if f is None: continue
        a, b, c = f
        if a <= 0: continue
        inl = [i for i in range(m) if a*pts[i][0]**2 + b*pts[i][0] + c == pts[i][1]]
        if best is None or len(inl) > best[0]: best = (len(inl), (a, b, c), inl)
    print('ch', ch, 'n', m, 'best inliers', best[0], 'coef', best[1], 'outlier idx', [i for i in range(m) if i not in best[2]])
    quads[ch] = best[1]

def solve(u, a, b, c, y):
    # a u^2 + b u + c = y ; u in [0,100000)
    D = b*b - 4*a*(c - y)
    if D < 0: return []
    r = isqrt(D)
    if r*r != D: return []
    out = []
    for num in (-b + r, -b - r):
        if num % (2*a) == 0:
            u = num // (2*a)
            if 0 <= u < 100000 and a*u*u + b*u + c == y: out.append(u)
    return sorted(set(out))

refs = []
for ch, y in targets:
    a, b, c = quads[ch]
    sols = solve(None, a, b, c, y)
    print('target', ch, y, '->', sols)
    refs.append(sols[0] if len(sols) == 1 else None)
ans1 = ','.join(str(r) for r in refs)
print('ans1:', ans1)
print('sha match:', hashlib.sha256(ans1.encode()).hexdigest() == ob['answer_sha256'], hashlib.sha256(ans1.encode()).hexdigest())

state['32'] = [ans0, ans1]
json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
try:
    c2 = lib.parse(lib.decrypt(byseq, 33, '\n'.join(state['32']).encode(), b'PI'))
    print('SEQ33 DECRYPT OK', c2[0][0]['record'], '|', c2[1][0]['record'])
except Exception as e:
    print('seq33 FAIL', repr(e))
