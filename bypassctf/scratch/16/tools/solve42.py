import sys, json, functools
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix, csr_matrix
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 42, '\n'.join(state['41']).encode(), b'PI'))

# ---------- record 0: Factory Interlock ----------
js = json.loads(cs[0][1]['job-shop.json'])
jobs = js['jobs']; nm = js['machines']; nj = len(jobs)
print('jobs', nj, 'machines', nm)
INF = 10**9

@functools.lru_cache(maxsize=None)
def f(prog, jr, mr):
    if all(p == 3 for p in prog): return max(mr)
    best = INF
    for j in range(nj):
        if prog[j] >= 3: continue
        m, d = jobs[j][prog[j]]
        start = max(jr[j], mr[m]); fin = start + d
        np_ = list(prog); np_[j] += 1
        njr = list(jr); njr[j] = fin
        nmr = list(mr); nmr[m] = fin
        v = f(tuple(np_), tuple(njr), tuple(nmr))
        if v < best: best = v
    return best

start = (tuple([0]*nj), tuple([0]*nj), tuple([0]*nm))
opt = f(*start)
print('opt makespan', opt, 'states', f.cache_info())
# reconstruct lex smallest
prog, jr, mr = start
seq = []
cur = opt
while not all(p == 3 for p in prog):
    for j in range(nj):
        if prog[j] >= 3: continue
        m, d = jobs[j][prog[j]]
        s = max(jr[j], mr[m]); fin = s + d
        np_ = list(prog); np_[j] += 1
        njr = list(jr); njr[j] = fin
        nmr = list(mr); nmr[m] = fin
        v = f(tuple(np_), tuple(njr), tuple(nmr))
        if v == cur:
            seq.append(j); prog = tuple(np_); jr = tuple(njr); mr = tuple(nmr); break
ans0 = f"{opt}|{','.join(map(str, seq))}"
print('ans0:', ans0)

# ---------- record 1: Projection Calc ----------
pj = json.loads(cs[1][1]['projection.json'])
W, H, MC = pj['width'], pj['height'], pj['max_cell']
rt, ct = pj['row_totals'], pj['column_totals']; ms = pj['measurements']; nf = pj['faults']
NV = W*H; NM = len(ms)
# variables: x (NV) int, z (NM) binary
n = NV + NM
rows = []
lb = []; ub = []
# row sums
for r in range(H):
    d = {r*W + c: 1 for c in range(W)}
    rows.append(d); lb.append(rt[r]); ub.append(rt[r])
for c in range(W):
    d = {r*W + c: 1 for r in range(H)}
    rows.append(d); lb.append(ct[c]); ub.append(ct[c])
BIG = 400
for k, mm in enumerate(ms):
    # dot - reading <= BIG*z ; reading - dot <= BIG*z
    r1 = {}; r2 = {}
    for i, a in enumerate(mm['mask']):
        if a: r1[i] = r1.get(i, 0) + a; r2[i] = r2.get(i, 0) + a
    r1[NV + k] = -BIG; r2[NV + k] = -BIG
    rows.append(r1); lb.append(-np.inf); ub.append(mm['reading'])
    rows.append(r2); lb.append(-np.inf); ub.append(-mm['reading'])
A = lil_matrix((len(rows), n))
for ri, d in enumerate(rows):
    for ci, v in d.items(): A[ri, ci] = v
c = np.zeros(n); c[NV:] = 1
lo = np.zeros(n); hi = np.zeros(n)
for i in range(NV): hi[i] = MC
for k in range(NM): hi[NV+k] = 1
integ = np.ones(n)
res = milp(c=c, constraints=LinearConstraint(csr_matrix(A), np.array(lb), np.array(ub)), integrality=integ, bounds=Bounds(lo, hi))
print('proj status', res.status, res.message, 'obj', res.fun)
x = np.round(res.x[:NV]).astype(int)
z = np.round(res.x[NV:]).astype(int)
print('cells', x.reshape(H, W).tolist())
print('z sum', z.sum(), 'faults', nf)
damaged = sorted(ms[k]['id'] for k in range(NM) if z[k] == 1)
print('damaged', damaged)
# verify equations
for k, mm in enumerate(ms):
    dot = sum(mm['mask'][i]*int(x[i]) for i in range(NV))
    if dot != mm['reading'] and z[k] != 1: print('MISMATCH', mm['id'])
grid = ''.join(str(v) for v in x)
ans1 = grid + '|' + ','.join(damaged)
print('ans1:', ans1)
# uniqueness check: fix objective value and see if another grid exists (not trivial); skip for now
state['42'] = [ans0, ans1]
json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
try:
    c2 = lib.parse(lib.decrypt(byseq, 43, '\n'.join(state['42']).encode(), b'PI'))
    print('SEQ43 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
except Exception as e:
    print('seq43 FAIL', repr(e))
