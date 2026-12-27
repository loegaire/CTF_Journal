import sys, json, hashlib, zlib, random, itertools
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 35, '\n'.join(state['34']).encode(), b'PI'))

# ---------- record 1: Adjacent Powers ----------
ob = json.loads(cs[1][1]['observations.json'])
probes = ob['probes']; target = ob['target']
p = {}
for x, y, z in probes:
    p[y] = z
print('p defined on', len(p), 'of 43; is permutation:', sorted(p) == list(range(43)), sorted(p.values()) == list(range(43)))
# cycle check
seen = set(); cur = 0; cyc = 0
while cur not in seen:
    seen.add(cur); cur = p[cur]; cyc += 1
print('cycle length', cyc, 'all', len(seen))
inv = {z: y for y, z in p.items()}
pre = [inv[t] for t in target]
ans1 = ','.join(map(str, pre))
print('ans1:', ans1)
print('sha match', hashlib.sha256(ans1.encode()).hexdigest() == ob['answer_sha256'])

# ---------- record 0: Prism Matrix ----------
cal = json.loads(cs[0][1]['calibration.json']); cap = json.loads(cs[0][1]['capture.json'])
P = cal['modulus']
perm = [2, 0, 3, 5, 4, 1]
# y[perm[j]] = exported[j]
def unperm(e):
    y = [0]*6
    for j in range(6): y[perm[j]] = e[j]
    return y
samples = cal['samples']
X = [[v % P for v in s['stimulus']] for s in samples]
Y = [unperm([v % P for v in s['exported']]) for s in samples]
sm = [s['id'] for s in samples]

def solve_mod(A, b, P):
    # solve A x = b over F_P; return x or None
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if M[r][col] % P: piv = r; break
        if piv is None: return None
        M[col], M[piv] = M[piv], M[col]
        inv = pow(M[col][col], -1, P)
        M[col] = [(v*inv) % P for v in M[col]]
        for r in range(n):
            if r != col and M[r][col] % P:
                f = M[r][col]
                M[r] = [(M[r][j] - f*M[col][j]) % P for j in range(n+1)]
    return [M[i][n] % P for i in range(n)]

def fit(ids):
    # build 7x7 system: rows [x_i..., 1] * row_of_Ab = y_i_coord
    A = [[X[i][0], X[i][1], X[i][2], X[i][3], X[i][4], X[i][5], 1] for i in ids]
    sols = []
    for c in range(6):
        b = [Y[i][c] for i in ids]
        x = solve_mod(A, b, P)
        if x is None: return None
        sols.append(x)  # [A[c][0..5], b[c]]
    return sols

def apply(sols, x):
    return [sum(sols[c][j]*x[j] for j in range(6)) + sols[c][6] for c in range(6)]

def apply_mod(sols, x):
    return [(sum(sols[c][j]*x[j] for j in range(6)) + sols[c][6]) % P for c in range(6)]

best = None
random.seed(0)
allids = list(range(len(samples)))
for it in range(20000):
    ids = random.sample(allids, 7)
    sols = fit(ids)
    if sols is None: continue
    inl = [i for i in allids if apply_mod(sols, X[i]) == Y[i]]
    if best is None or len(inl) > best[0]:
        best = (len(inl), sols, inl)
        print('iter', it, 'inliers', len(inl))
    if best[0] == len(samples) - cal['sample_faults']: break
print('best inliers', best[0], 'expected', len(samples) - cal['sample_faults'])
sols = best[1]; inliers = set(best[2])
bad = sorted(sm[i] for i in range(len(samples)) if i not in inliers)
print('bad sample ids', len(bad), bad)
# check uniqueness / count of other models? assume fine
# invert affine map: solve A x + b = y
# build inverse via solving 6x6 system for each basis
Mm = [[sols[c][j] % P for j in range(6)] for c in range(6)]
bb = [sols[c][6] % P for c in range(6)]
# inverse matrix
def inv_mat(M):
    n = len(M)
    A = [row[:] + [1 if i == j else 0 for j in range(n)] for i, row in enumerate(M)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if A[r][col] % P: piv = r; break
        if piv is None: return None
        A[col], A[piv] = A[piv], A[col]
        iv = pow(A[col][col], -1, P)
        A[col] = [(v*iv) % P for v in A[col]]
        for r in range(n):
            if r != col and A[r][col] % P:
                f = A[r][col]
                A[r] = [(A[r][j] - f*A[col][j]) % P for j in range(2*n)]
    return [row[n:] for row in A]
Minv = inv_mat(Mm)
print('invertible', Minv is not None)
def aff_inv(y):
    t = [(y[c] - bb[c]) % P for c in range(6)]
    return [sum(Minv[r][c]*t[c] for c in range(6)) % P for r in range(6)]
# capture
alphabet = cap['alphabet']
blocks = cap['blocks']; initfb = cap['initial_feedback']
prev = initfb
plain = []
for bi, blk in enumerate(blocks):
    y = unperm([v % P for v in blk])
    x = aff_inv(y)
    p = [(x[j] - prev[j]) % P for j in range(6)]
    plain += p
    prev = y
msg = ''.join(alphabet[v] for v in plain)
print('msg:', msg)
print('msg len', len(msg), 'crc32', zlib.crc32(msg.encode()) & 0xffffffff, 'given', cap['crc32'])
ans0 = f"{msg}|{','.join(bad)}"
print('ans0:', ans0)
state['35'] = [ans0, ans1]
json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
try:
    c2 = lib.parse(lib.decrypt(byseq, 36, '\n'.join(state['35']).encode(), b'PI'))
    print('SEQ36 DECRYPT OK', c2[0][0]['record'], '|', c2[1][0]['record'])
except Exception as e:
    print('seq36 FAIL', repr(e))
