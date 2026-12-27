import sys, json, random
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 50, '\n'.join(state['49']).encode(), b'PI'))

# ---------- record 0: Binary Lattice ----------
bl = json.loads(cs[0][1]['binary-calibration.json'])
W = bl['width']; traces = bl['traces']; capture = bl['capture']; maxf = bl['max_faults_per_output_bit']
print('width', W, 'traces', len(traces), 'capture', len(capture), 'maxf', maxf)

def gf2_solve(rows, rhs, nvars):
    # rows: list of ints (bitmask of vars), rhs list; returns solution int or None
    M = [(rows[i], rhs[i]) for i in range(len(rows))]
    piv = {}
    r = 0
    for col in range(nvars):
        p = None
        for i in range(r, len(M)):
            if (M[i][0] >> col) & 1: p = i; break
        if p is None: continue
        M[r], M[p] = M[p], M[r]
        for i in range(len(M)):
            if i != r and ((M[i][0] >> col) & 1):
                M[i] = (M[i][0] ^ M[r][0], M[i][1] ^ M[r][1])
        r += 1
    # check consistency
    for i in range(r, len(M)):
        if M[i][0] == 0 and M[i][1]: return None
    if r < nvars: return None
    sol = 0
    for i in range(nvars):
        if M[i][1]: sol |= 1 << i
    return sol

random.seed(11)
masks = []; consts = []
for j in range(W):
    samples = [((x >> 0) & 0, 0, 0) for _ in range(0)]
    obs = [((t[0], (t[1] >> j) & 1)) for t in traces]
    found = None
    for it in range(20000):
        ids = random.sample(range(len(obs)), W+1)
        rows = [obs[i][0] | (1 << W) for i in ids]   # include constant var at position W
        rhs = [obs[i][1] for i in ids]
        sol = gf2_solve(rows, rhs, W+1)
        if sol is None: continue
        err = sum(1 for (x, y) in obs if (((bin(x & sol).count('1') + 0) & 1) and False))
        errs = 0
        for (x, y) in obs:
            val = ((x & sol).bit_count() & 1) ^ ((sol >> W) & 1)
            if val != y: errs += 1
        if errs <= maxf:
            found = (sol, errs); break
    assert found is not None, j
    sol, errs = found
    masks.append(sol & ((1 << W)-1)); consts.append((sol >> W) & 1)
    print('bit', j, 'errs', errs, 'mask', hex(masks[-1]), 'const', consts[-1])

# check invertibility: M rows = masks (row j = mask for output bit j)
# Solve M x = t over GF(2): build inverse columns by solving M x = e_k
def solve_M(Mrows, t):
    # unknowns x (W bits); equations: for each row j: parity(Mrows[j] & x) = t_j
    rows = Mrows[:]; rhs = [(t >> j) & 1 for j in range(W)]
    # gaussian elimination
    A = [rows[i] | (rhs[i] << W) for i in range(W)]
    r = 0
    where = [-1]*W
    for col in range(W):
        p = None
        for i in range(r, W):
            if (A[i] >> col) & 1: p = i; break
        if p is None: continue
        A[r], A[p] = A[p], A[r]
        for i in range(W):
            if i != r and ((A[i] >> col) & 1): A[i] ^= A[r]
        where[col] = r; r += 1
    if r < W: return None
    x = 0
    for col in range(W):
        if (A[where[col]] >> W) & 1: x |= 1 << col
    return x

# invertibility test
for k in range(W):
    assert solve_M(masks, 1 << k) is not None
print('matrix invertible')
out = []
for y in capture:
    t = y
    for j in range(W):
        if consts[j]: t ^= 1 << j
    x = solve_M(masks, t)
    out.append(f"{x:05x}")
ans0 = ','.join(out)
print('ans0:', ans0)

# ---------- record 1: Sequence Alignment ----------
al = json.loads(cs[1][1]['alignment.json'])
f = al['first']; s = al['second']; sub = al['substitution']; de = al['deletion']; ins = al['insertion']
n, m = len(f), len(s)
INF = 10**9
dp = [[INF]*(m+1) for _ in range(n+1)]
dp[n][m] = 0
for i in range(n, -1, -1):
    for j in range(m, -1, -1):
        if i == n and j == m: continue
        best = INF
        if i < n: best = min(best, de[f[i]] + dp[i+1][j])
        if j < m: best = min(best, ins[s[j]] + dp[i][j+1])
        if i < n and j < m: best = min(best, sub[f[i]][s[j]] + dp[i+1][j+1])
        dp[i][j] = best
print('opt cost', dp[0][0])
i = j = 0; ops = []
while i < n or j < m:
    c = dp[i][j]
    if i < n and de[f[i]] + dp[i+1][j] == c:
        ops.append('D'); i += 1
    elif j < m and ins[s[j]] + dp[i][j+1] == c:
        ops.append('I'); j += 1
    else:
        assert i < n and j < m and sub[f[i]][s[j]] + dp[i+1][j+1] == c
        ops.append('M'); i += 1; j += 1
ans1 = f"{dp[0][0]}|{''.join(ops)}"
print('ans1 len', len(ops), ans1[:100])
state['50'] = [ans0, ans1]
json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
try:
    c2 = lib.parse(lib.decrypt(byseq, 51, '\n'.join(state['50']).encode(), b'PI'))
    print('SEQ51 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
except Exception as e:
    print('seq51 FAIL', repr(e))
