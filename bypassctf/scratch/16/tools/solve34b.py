import sys, json
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix, csr_matrix
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 34, '\n'.join(state['33']).encode(), b'PI'))
sc = json.loads(cs[1][1]['schedule.json'])
jobs = sc['jobs']; crews = sc['crews']; fees = sc['fees']; it = sc['initial_travel']
tt = sc['transfer_time']; tf = sc['transfer_fee']; tc = sc['travel_charge']
NJ, NC = len(jobs), len(crews)

opts = []  # dict: crew, j1, j2, cost, eq_intervals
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
            opts.append({'crew': ci, 'j1': j1, 'j2': j2, 'cost': cost, 'eq': eqs, 'st1': st1, 'f1': f1, 'st2': st2, 'f2': f2})
n = len(opts)
print('total options', n)

def conflicts(a, b):
    if a['crew'] == b['crew']: return False
    for (s1, e1) in a['eq']:
        for (s2, e2) in b['eq']:
            if s1 < e2 and s2 < e1: return True
    return False
eq_opts = [i for i, o in enumerate(opts) if o['eq']]
print('equipment options', len(eq_opts))
pairs = []
for ii in range(len(eq_opts)):
    a = eq_opts[ii]
    for jj in range(ii+1, len(eq_opts)):
        b = eq_opts[jj]
        if conflicts(opts[a], opts[b]): pairs.append((a, b))
print('conflict pairs', len(pairs))

# Build MILP
rows = NC + NJ + len(pairs)
A = lil_matrix((rows, n), dtype=float)
lb = np.zeros(rows); ub = np.zeros(rows)
for i, o in enumerate(opts):
    A[o['crew'], i] = 1
for ci in range(NC): lb[ci] = ub[ci] = 1
for i, o in enumerate(opts):
    A[NC + o['j1'], i] = 1; A[NC + o['j2'], i] = 1
for j in range(NJ): lb[NC+j] = ub[NC+j] = 1
for k, (a, b) in enumerate(pairs):
    A[NC+NJ+k, a] = 1; A[NC+NJ+k, b] = 1; ub[NC+NJ+k] = 1; lb[NC+NJ+k] = -np.inf
c = np.array([o['cost'] for o in opts], dtype=float)
res = milp(c=c, constraints=LinearConstraint(csr_matrix(A), lb, ub), integrality=np.ones(n), bounds=Bounds(0, 1))
print('status', res.status, res.message, 'objective', res.fun)
x = np.round(res.x).astype(int)
sel = [i for i in range(n) if x[i] == 1]
for i in sel:
    o = opts[i]; print(crews[o['crew']]['id'], f"J{o['j1']:02d}>J{o['j2']:02d}", 'cost', o['cost'], 'eq', o['eq'], 'st1', o['st1'], 'f1', o['f1'], 'st2', o['st2'], 'f2', o['f2'])
print('check covered jobs', sorted([opts[i]['j1'] for i in sel] + [opts[i]['j2'] for i in sel]))
json.dump({'n': n, 'opt': [{'crew': o['crew'], 'j1': o['j1'], 'j2': o['j2'], 'cost': o['cost']} for o in opts],
           'sel': sel}, open('/home/thinh/ctf/bypassctf/scratch/16/tools/sched34.json', 'w'))
