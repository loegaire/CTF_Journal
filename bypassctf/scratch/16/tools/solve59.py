import sys, json, itertools, random
import numpy as np
from collections import Counter, defaultdict
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 59, '\n'.join(state['58']).encode(), b'PI'))

# ---------- record 0: Network Projection ----------
net = json.loads(cs[0][1]['network.json'])
nodes = net['nodes']; lc = net['label_calibration']; tests = net['probe_tests']
N = len(nodes)
print('N', N, 'ncal', len(lc), 'ntests', len(tests), 'maxcorr', net['max_corrupt_per_channel'])
# infer export permutation from label_calibration
votes = [Counter() for _ in range(N)]
for x, e in lc:
    for j in range(N):
        row = [i for i in range(N) if x[i] == e[j]]
        if len(row) == 1: votes[j][row[0]] += 1
perm = []
amb = 0
for j in range(N):
    cand, c = votes[j].most_common(1)[0]
    perm.append(cand); amb += (c < len(lc) - 2)
print('perm', perm)
print('is perm', sorted(perm) == list(range(N)), 'weak slots', amb)
# check each calibration obs against perm
for k, (x, e) in enumerate(lc):
    ok = all(x[perm[j]] == e[j] for j in range(N))
    if not ok: print('  damaged cal', k)
# canonical measurements: y[perm[j]] = e[j]
Y = []
for t in tests:
    e = t['measured']; y = [None]*N
    for j in range(N): y[perm[j]] = e[j]
    Y.append(y)
# solve adjacency rows
probes = [t['probe'] for t in tests]
random.seed(1)
rows = []
for i in range(N):
    ys = [Y[t][i] for t in range(len(tests))]
    found = None
    for it in range(30000):
        ids = random.sample(range(len(tests)), N)
        A = np.array([[probes[t][j] for j in range(N)] for t in ids], dtype=float)
        b = np.array([ys[t] for t in ids], dtype=float)
        try:
            sol = np.linalg.solve(A, b)
        except np.linalg.LinAlgError:
            continue
        cand = np.rint(sol)
        if np.abs(sol - cand).max() > 1e-6: continue
        cand = cand.astype(int)
        agree = sum(1 for t in range(len(tests)) if sum(int(cand[j])*probes[t][j] for j in range(N)) == ys[t])
        if agree >= len(tests) - net['max_corrupt_per_channel']:
            found = (cand, agree); break
    if found is None: print('ROW', i, 'NOT FOUND'); rows.append(None); continue
    cand, agree = found
    rows.append(cand)
    print('row', i, 'agree', agree, '/', len(tests), 'ones', int(cand.sum()), 'diag', cand[i])
# check symmetry
symok = True
for i in range(N):
    for j in range(N):
        if rows[i][j] != rows[j][i]: symok = False
print('symmetric', symok)
edges = []
for i in range(N):
    for j in range(i+1, N):
        if rows[i][j] == 1: edges.append(f"{nodes[i]}>{nodes[j]}")
edges_s = sorted(edges)
print('nedges', len(edges_s))
ans0 = ','.join(edges_s) + '|' + ','.join(map(str, perm))
print('ans0:', ans0[:300], '...')

# ---------- record 1: Matching Vault ----------
lr = json.loads(cs[1][1]['left-register.json']); rr = json.loads(cs[1][1]['right-register.json'])
L = lr['records']; R = rr['records']; cal = rr['calibration']; cf = rr['calibration_faults']
print('nL', len(L), 'nR', len(R), 'ncal', len(cal), 'calfaults', cf, 'recfaults', rr['record_faults_per_signature'])
def find_transform():
    best = None
    for perm in itertools.permutations(range(5)):
        for signs in itertools.product((1, -1), repeat=5):
            offs = Counter()
            for lv, rv in cal:
                off = tuple(rv[j] - signs[j]*lv[perm[j]] for j in range(5))
                offs[off] += 1
            for off, c in offs.items():
                if best is None or c > best[0]: best = (c, perm, signs, off)
    return best
cnt, perm, signs, off = find_transform()
print('calibration fit', cnt, 'of', len(cal), 'perm', perm, 'signs', signs, 'off', off)
def transform(lv): return [signs[j]*lv[perm[j]] + off[j] for j in range(5)]
# verify calibration: damaged ones
for k, (lv, rv) in enumerate(cal):
    if transform(lv) != list(rv): print('  damaged cal', k)
# match records
mapping = {}
for lrec in L:
    tv = transform(lrec['signature'])
    cands = []
    for rrec in R:
        agree = sum(1 for j in range(5) if rrec['signature'][j] == tv[j])
        if agree >= 5 - rr['record_faults_per_signature']: cands.append((agree, rrec['id']))
    if len(cands) != 1: print('MATCH ISSUE', lrec['id'], cands)
    mapping[lrec['id']] = cands[0][1]
print('matched', len(mapping), 'unique', len(set(mapping.values())))
ans1 = ','.join(f"{k}:{mapping[k]}" for k in sorted(mapping))
print('ans1:', ans1[:300])
state['59'] = [ans0, ans1]
json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
try:
    c2 = lib.parse(lib.decrypt(byseq, 60, '\n'.join(state['59']).encode(), b'PI'))
    print('SEQ60 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
except Exception as e:
    print('seq60 FAIL', repr(e))
