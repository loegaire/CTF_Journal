import sys, json, numpy as np
from collections import Counter, defaultdict
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix, csr_matrix
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 40, '\n'.join(state['39']).encode(), b'PI'))
sr = json.loads(cs[1][1]['short-reads.json'])
reads = sr['reads']; depth = sr['nominal_depth']; L = sr['length']; anchor = sr['anchor']; k = sr['k']
comp = str.maketrans('ACGT', 'TGCA')
def rc(s): return s.translate(comp)[::-1]
cnt = Counter(reads)
classes = defaultdict(int)
for r, c in cnt.items(): classes[min(r, rc(r))] += c
sel = {can: round(t/depth) for can, t in classes.items() if round(t/depth) > 0}
cls = sorted(sel); n = len(cls)
M = [sel[c] for c in cls]

eqs = defaultdict(lambda: [dict(), 0.0])
for i, c in enumerate(cls):
    r = rc(c)
    for node, sgn in ((c[:16], 1), (c[1:], -1), (r[:16], -1), (r[1:], 1)):
        d = eqs[node][0]; d[i] = d.get(i, 0) + sgn
    for node, sgn in ((r[:16], 1), (r[1:], -1)):
        eqs[node][1] -= sgn * M[i]
eq_items = list(eqs.items())
neq = len(eq_items)
A = lil_matrix((neq, n)); rhs = np.zeros(neq)
for r_i, (node, (d, rr)) in enumerate(eq_items):
    for col, v in d.items(): A[r_i, col] = v
    rhs[r_i] = rr
A = csr_matrix(A)
print('n', n, 'neq', neq, 'sumM', sum(M))

sols = []
for it in range(40):
    ncut = len(sols)
    nv = n + 2*n*ncut
    nrows = neq + 2*n*ncut + ncut
    Ab = lil_matrix((nrows, nv)); lb = []; ub = []
    for r_i in range(neq):
        for col, v in zip(A.getrow(r_i).indices, A.getrow(r_i).data): Ab[r_i, col] = v
    for r_i in range(neq): lb.append(rhs[r_i]); ub.append(rhs[r_i])
    for kk in range(ncut):
        xs = sols[kk]; off = n + 2*n*kk
        for i in range(n):
            r1 = neq + 2*n*kk + i
            Ab[r1, off+i] = 1; Ab[r1, i] = -1; lb.append(-xs[i]); ub.append(np.inf)
            r2 = neq + 2*n*kk + n + i
            Ab[r2, off+i] = 1; Ab[r2, i] = 1; lb.append(xs[i]); ub.append(np.inf)
        r3 = neq + 2*n*ncut + kk
        for i in range(n): Ab[r3, off+i] = 1
        lb.append(1); ub.append(np.inf)
    blo = np.zeros(nv); bhi = np.full(nv, np.inf)
    for i in range(n): bhi[i] = M[i]
    integ = np.zeros(nv); integ[:n] = 1
    res = milp(c=np.zeros(nv), constraints=LinearConstraint(csr_matrix(Ab), np.array(lb), np.array(ub)),
               integrality=integ, bounds=Bounds(blo, bhi))
    if res.status != 0:
        print('enum done at', len(sols), res.message); break
    x = np.round(res.x[:n]).astype(int).tolist()
    sols.append(x)
    print('balance solution', len(sols)-1, 'sum', sum(x), 'nonzero', sum(1 for v in x if v))
json.dump(sols, open('/home/thinh/ctf/bypassctf/scratch/16/tools/bal40.json', 'w'))
print('total balance solutions', len(sols))
