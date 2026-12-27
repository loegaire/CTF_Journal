import sys, json, itertools, random
from collections import Counter, defaultdict
from fractions import Fraction
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 46, '\n'.join(state['45']).encode(), b'PI'))
rc = json.loads(cs[0][1]['relative-control.json']); br = json.loads(cs[0][1]['beacon-ranges.json'])
ties = rc['ties']; scales = rc['scales']; gpp = rc['genuine_per_pair']
bypair = defaultdict(list)
for t in ties: bypair[(t['a'], t['b'])].append(t)

# --- solve pair transforms (r*M, off) ---
mats = [(p, sg) for p in itertools.permutations(range(3)) for sg in itertools.product((1, -1), repeat=3)]
ratios = sorted(set(Fraction(a, b) for a in scales for b in scales))
def mat_of(perm, sg):
    M = [[Fraction(0)]*3 for _ in range(3)]
    for i in range(3): M[i][perm[i]] = Fraction(sg[i])
    return M
def matmul(A, B):
    return [[sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def matvec(A, v):
    return [sum(A[i][k]*v[k] for k in range(3)) for i in range(3)]
def matinv(A):
    # 3x3 exact inverse via fractions
    a = A
    det = (a[0][0]*(a[1][1]*a[2][2]-a[1][2]*a[2][1]) - a[0][1]*(a[1][0]*a[2][2]-a[1][2]*a[2][0]) + a[0][2]*(a[1][0]*a[2][1]-a[1][1]*a[2][0]))
    cof = [[0]*3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            r = [k for k in range(3) if k != i]; c = [k for k in range(3) if k != j]
            minor = a[r[0]][c[0]]*a[r[1]][c[1]] - a[r[0]][c[1]]*a[r[1]][c[0]]
            cof[j][i] = ((-1)**(i+j)) * minor / det
    return cof

pair_tf = {}
for pair, ts in bypair.items():
    for perm, sg in mats:
        for r in ratios:
            M = [[r*x for x in row] for row in mat_of(perm, sg)]
            offs = Counter()
            for t in ts:
                m = matvec(M, t['a_local'])
                off = tuple(Fraction(t['b_local'][i]) - m[i] for i in range(3))
                offs[off] += 1
            for off, c in offs.items():
                if c == gpp and all(o.denominator == 1 for o in off):
                    pair_tf[pair] = (M, [Fraction(int(o)) for o in off])
assert len(pair_tf) == len(bypair)

# --- compose global transforms T_F: frame -> global F0 ---
# T_a = T_b o T_ab ; T_b = T_a o T_ab^{-1} ; T_a = T_b o T_ab
frames = rc['frames']; gf = rc['global_frame']
T = {gf: ([[Fraction(1 if i == j else 0) for j in range(3)] for i in range(3)], [Fraction(0)]*3)}
changed = True
while changed:
    changed = False
    for (a, b), (M, off) in pair_tf.items():
        if a in T and b not in T:
            # T_b = T_a o T_ab^{-1}
            Ta, ta = T[a]; Mi = matinv(M); t_inv = matvec(Mi, [-x for x in off])
            T[b] = (matmul(Ta, Mi), [x + y for x, y in zip(matvec(Ta, t_inv), ta)]); changed = True
        elif b in T and a not in T:
            # T_a = T_b o T_ab
            Tb, tb = T[b]
            T[a] = (matmul(Tb, M), [x + y for x, y in zip(matvec(Tb, off), tb)]); changed = True
print('frames transforms:')
for f in frames:
    M, t = T[f]
    print(' ', f, [[str(x) for x in row] for row in M], [str(x) for x in t])
# verify T_a = T_b o T_ab for all pairs
for (a, b), (M, off) in pair_tf.items():
    lhs = T[a]; rhs = (matmul(T[b][0], M), [x + y for x, y in zip(matvec(T[b][0], off), T[b][1])])
    assert lhs == rhs, (a, b)
print('pair consistency OK')
# check T_F have integer scale & perm & integer offset
for f in frames:
    M, t = T[f]
    assert all(x.denominator == 1 for row in M for x in row) and all(x.denominator == 1 for x in t), f
# classify ties
bad_ctrl = []
for t in ties:
    a, b = t['a'], t['b']
    Ta, ta = T[a]; Tb, tb = T[b]
    ga = [Ta[i][j]*t['a_local'][j] for i in range(3) for j in range(3)]
    ga = [sum(Ta[i][j]*t['a_local'][j] for j in range(3)) + ta[i] for i in range(3)]
    gb = [sum(Tb[i][j]*t['b_local'][j] for j in range(3)) + tb[i] for i in range(3)]
    if ga != gb: bad_ctrl.append(t['id'])
bad_ctrl = sorted(bad_ctrl)
print('corrupted control ids', len(bad_ctrl), bad_ctrl)

# --- stations -> global ---
stations = []
for st in br['stations']:
    f = st['frame']; M, t = T[f]
    g = [int(sum(M[i][j]*st['local'][j] for j in range(3)) + t[i]) for i in range(3)]
    stations.append((st['id'], g, st['squared_range']))
print('stations', len(stations), stations[:2])
lo, hi = br['bounds']; gr = br['genuine_ranges']
# RANSAC beacon
lines = []
for i, j in itertools.combinations(range(len(stations)), 2):
    _, gi, di = stations[i]; _, gj, dj = stations[j]
    a = [2*(gi[k]-gj[k]) for k in range(3)]
    c = sum(gi[k]**2 for k in range(3)) - sum(gj[k]**2 for k in range(3)) - di + dj
    if any(a): lines.append((a, c, i, j))
print('lines', len(lines))
random.seed(7)
def solve3(l1, l2, l3):
    A = [l1[0], l2[0], l3[0]]; b = [l1[1], l2[1], l3[1]]
    # Cramer with Fractions
    def det(M): return (M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1]) - M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0]) + M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0]))
    D = det(A)
    if D == 0: return None
    Dx = det([[b[0], A[0][1], A[0][2]], [b[1], A[1][1], A[1][2]], [b[2], A[2][1], A[2][2]]])
    Dy = det([[A[0][0], b[0], A[0][2]], [A[1][0], b[1], A[1][2]], [A[2][0], b[2], A[2][2]]])
    Dz = det([[A[0][0], A[0][1], b[0]], [A[1][0], A[1][1], b[1]], [A[2][0], A[2][1], b[2]]])
    if any(x % D for x in (Dx, Dy, Dz)): return None
    return (Dx//D, Dy//D, Dz//D)
def matches(B):
    return [sid for sid, g, d in stations if sum((g[k]-B[k])**2 for k in range(3)) == d]
best = None; found = None
seen = set()
for it in range(200000):
    l1, l2, l3 = random.choice(lines), random.choice(lines), random.choice(lines)
    B = solve3(l1, l2, l3)
    if B is None: continue
    if any(Bi < lo or Bi > hi for Bi in B): continue
    if B in seen: continue
    seen.add(B)
    m = matches(B)
    if best is None or len(m) > best[0]: best = (len(m), B, m)
    if len(m) == gr: found = (B, m); break
print('best', best[0] if best else None, best[1] if best else None, 'found', found is not None)
# exhaustive verification over candidate integer points from line intersections is expensive; rely on count
B, m = found if found else (best[1], best[2])
print('B', B, 'matches', len(m))
bad_r = sorted(sid for sid, g, d in stations if sid not in set(m))
print('bad range ids', len(bad_r), bad_r)
ans0 = f"{B[0]},{B[1]},{B[2]}|{','.join(bad_ctrl)}|{','.join(bad_r)}"
print('ans0:', ans0)
json.dump({'ans0': ans0, 'B': B, 'bad_ctrl': bad_ctrl, 'bad_r': bad_r}, open('/home/thinh/ctf/bypassctf/scratch/16/tools/rel46.json', 'w'))
