import sys, json
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix, csr_matrix, vstack
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 57, '\n'.join(state['56']).encode(), b'PI'))
sc = json.loads(cs[0][1]['schedule.json'])
print('keys', list(sc.keys()))
jobs = sc['jobs']; crews = sc['crews']; fees = sc['fees']; it = sc['initial_travel']
tt = sc['transfer_time']; tf = sc['transfer_fee']; tc = sc['travel_charge']
NJ, NC = len(jobs), len(crews)
opts = []
for ci in range(NC):
    for j1 in range(NJ):
        if fees[ci][j1] is None: continue
        st1 = max(jobs[j1]['earliest'], crews[ci]['ready'] + it[ci][j1]); f1 = st1 + jobs[j1]['duration']
        if f1 > jobs[j1]['latest_finish']: continue
        for j2 in range(NJ):
            if j2 == j1 or fees[ci][j2] is None: continue
            st2 = max(jobs[j2]['earliest'], f1 + tt[j1][j2]); f2 = st2 + jobs[j2]['duration']
            if f2 > jobs[j2]['latest_finish']: continue
            cost = fees[ci][j1] + fees[ci][j2] + tf[j1][j2] + it[ci][j1] * tc
            eqs = []
            if jobs[j1]['equipment']: eqs.append((st1, f1))
            if jobs[j2]['equipment']: eqs.append((st2, f2))
            opts.append({'crew': ci, 'j1': j1, 'j2': j2, 'cost': cost, 'eq': eqs})
n = len(opts)
print('options', n)
eq_opts = [i for i, o in enumerate(opts) if o['eq']]
pairs = []
for ii in range(len(eq_opts)):
    a = eq_opts[ii]; oa = opts[a]
    for jj in range(ii+1, len(eq_opts)):
        b = eq_opts[jj]; ob = opts[b]
        if oa['crew'] == ob['crew']: continue
        if any(s1 < e2 and s2 < e1 for (s1, e1) in oa['eq'] for (s2, e2) in ob['eq']): pairs.append((a, b))
print('conflict pairs', len(pairs))
rows = NC + NJ + len(pairs)
A = lil_matrix((rows, n), dtype=float)
lb = np.zeros(rows); ub = np.zeros(rows)
for i, o in enumerate(opts): A[o['crew'], i] = 1
for ci in range(NC): lb[ci] = ub[ci] = 1
for i, o in enumerate(opts): A[NC+o['j1'], i] = 1; A[NC+o['j2'], i] = 1
for j in range(NJ): lb[NC+j] = ub[NC+j] = 1
for k, (a, b) in enumerate(pairs):
    A[NC+NJ+k, a] = 1; A[NC+NJ+k, b] = 1; ub[NC+NJ+k] = 1; lb[NC+NJ+k] = -np.inf
c = np.array([o['cost'] for o in opts], dtype=float)
A = csr_matrix(A)
cons = LinearConstraint(A, lb, ub)
def solve_with_fixed(fixed, cap=None):
    lo = np.zeros(n); hi = np.ones(n)
    for i in fixed: lo[i] = 1; hi[i] = 1
    bnds = Bounds(lo, hi)
    if cap is not None:
        A2 = vstack([A, csr_matrix(c.reshape(1, -1))])
        lb2 = np.append(lb, -np.inf); ub2 = np.append(ub, cap)
        return milp(c=c, constraints=LinearConstraint(A2, lb2, ub2), integrality=np.ones(n), bounds=bnds)
    return milp(c=c, constraints=cons, integrality=np.ones(n), bounds=bnds)
r0 = solve_with_fixed([])
OPT = int(round(r0.fun))
print('OPT', OPT)
fixed = []
for ci in range(NC):
    cands = sorted([i for i in range(n) if opts[i]['crew'] == ci], key=lambda i: (opts[i]['j1'], opts[i]['j2']))
    chosen = None
    for cand in cands:
        r = solve_with_fixed(fixed + [cand], cap=OPT)
        if r.status == 0 and r.fun is not None and int(round(r.fun)) <= OPT:
            chosen = cand; break
    print('crew', crews[ci]['id'], 'chosen', f"J{opts[chosen]['j1']:02d}>J{opts[chosen]['j2']:02d}")
    fixed.append(chosen)
parts = [f"{crews[opts[i]['crew']]['id']}:J{opts[i]['j1']:02d}>J{opts[i]['j2']:02d}" for i in fixed]
ans0 = '|'.join(parts) + f'|{OPT}'
print('ans0:', ans0)
print('sum cost', sum(opts[i]['cost'] for i in fixed))
cov = sorted([opts[i]['j1'] for i in fixed] + [opts[i]['j2'] for i in fixed])
print('cover ok', cov == list(range(NJ)))
ans1 = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/tools/column57.json'))['ans1']
state['57'] = [ans0, ans1]
json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
try:
    c2 = lib.parse(lib.decrypt(byseq, 58, '\n'.join(state['57']).encode(), b'PI'))
    print('SEQ58 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
except Exception as e:
    print('seq58 FAIL', repr(e))
