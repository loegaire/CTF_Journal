import sys, json, random, hashlib
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 48, '\n'.join(state['47']).encode(), b'PI'))
ob = json.loads(cs[1][1]['observations.json'])
p = ob['p']; probes = ob['probes']; target = ob['target']
print('p', p, 'nprobes', len(probes), 'ntarget', len(target))

def solve_mod(A, b, p):
    n = len(A)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if M[r][col] % p: piv = r; break
        if piv is None: return None
        M[col], M[piv] = M[piv], M[col]
        inv = pow(M[col][col], -1, p)
        M[col] = [(v*inv) % p for v in M[col]]
        for r in range(n):
            if r != col and M[r][col] % p:
                f = M[r][col]
                M[r] = [(M[r][j] - f*M[col][j]) % p for j in range(n+1)]
    return [M[i][n] % p for i in range(n)]

def fit(ids):
    # rows: [x0..x5, 1] (7) -> each output coord
    A = [list(probes[i][0]) + [1] for i in ids]
    out = []
    for c in range(6):
        b = [probes[i][1][c] % p for i in ids]
        sol = solve_mod(A, b, p)
        if sol is None: return None
        out.append(sol)
    return out  # out[c][0..5] = M[c], out[c][6] = b[c]

def predict(Mb, x):
    return [(sum(Mb[c][j]*x[j] for j in range(6)) + Mb[c][6]) % p for c in range(6)]

random.seed(3)
best = None; good = None
for it in range(20000):
    ids = random.sample(range(len(probes)), 7)
    Mb = fit(ids)
    if Mb is None: continue
    dists = []
    for (x, y) in probes:
        pr = predict(Mb, x)
        d = sum(1 for c in range(6) if pr[c] != y[c] % p)
        dists.append(d)
    inl = sum(1 for d in dists if d <= 1)
    exact = sum(1 for d in dists if d == 0)
    if best is None or inl > best[0]:
        best = (inl, exact, Mb, dists); print('it', it, 'inl', inl, 'exact', exact)
    if inl == len(probes) and exact == len(probes) - 5:
        good = (Mb, dists); break
print('found', good is not None, 'best inl', best[0], 'exact', best[1])
Mb = good[0] if good else best[2]
dists = good[1] if good else best[3]
print('dist hist', {d: dists.count(d) for d in set(dists)})
# invert affine map: x = M^{-1}(y - b)
A = [[Mb[c][j] % p for j in range(6)] for c in range(6)]
# inverse via solving for each basis
Minv = []
for k in range(6):
    e = [1 if i == k else 0 for i in range(6)]
    col = solve_mod(A, e, p)
    Minv.append(col)
# Minv[k] = column k? solve M x = e_k gives x = column k of M^{-1}
def inv_map(y):
    t = [(y[c] - Mb[c][6]) % p for c in range(6)]
    return [sum(Minv[k][i]*t[k] for k in range(6)) % p for i in range(6)]
cells = []
for y in target:
    x = inv_map(y)
    cells.extend(x)
print('cells', cells)
while cells and cells[-1] == 0: cells.pop()
msg = bytes(cells)
print('msg', msg)
try:
    s = msg.decode('ascii')
    print('ascii', s, 'sha', hashlib.sha256(s.encode()).hexdigest() == ob['answer_sha256'])
    ans1 = s
except Exception as e:
    print('decode error', e); ans1 = None
ans0 = '1,7,8,0,3,5,9,6,2,4,10|7517'
if ans1:
    state['48'] = [ans0, ans1]
    json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
    try:
        c2 = lib.parse(lib.decrypt(byseq, 49, '\n'.join(state['48']).encode(), b'PI'))
        print('SEQ49 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
    except Exception as e:
        print('seq49 FAIL', repr(e))
