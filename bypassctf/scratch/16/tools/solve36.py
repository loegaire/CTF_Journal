import sys, json, itertools, zlib
from collections import Counter
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 36, '\n'.join(state['35']).encode(), b'PI'))

# ---------- record 0: Phase Mesh ----------
mesh = json.loads(cs[0][1]['phase-mesh.json'])
P = mesh['modulus']; nodes = mesh['nodes']; readings = mesh['readings']
print('faults field', mesh.get('faults'))
idx = {n: i for i, n in enumerate(nodes)}
N = len(nodes)
d = {}
for r in readings:
    a, b = idx[r['a']], idx[r['b']]; v = r['delta'] % P
    d[(a, b)] = v; d[(b, a)] = (-v) % P
anchor, aval = mesh['anchor']; ai = idx[anchor]; aval %= P
phase = [None]*N; phase[ai] = aval
for v in range(N):
    if v == ai: continue
    votes = Counter()
    for u in range(N):
        if u == v or u == ai: continue
        cand = (aval + d[(ai, u)] + d[(u, v)]) % P
        votes[cand] += 1
    votes[(aval + d[(ai, v)]) % P] += 1
    phase[v] = votes.most_common(1)[0][0]
# coordinate ascent
for it in range(50):
    changed = False
    for v in range(N):
        if v == ai: continue
        sc = Counter()
        for u in range(N):
            if u == v: continue
            sc[(phase[u] + d[(u, v)]) % P] += 1
        best, cnt = sc.most_common(1)[0]
        if phase[v] != best:
            phase[v] = best; changed = True
    if not changed: break
print('ICM iterations', it, 'stable')
bad = []
for r in readings:
    a, b = idx[r['a']], idx[r['b']]
    if (phase[b] - phase[a]) % P != r['delta'] % P:
        bad.append(r['id'])
print('inconsistent edges', len(bad), 'faults field', mesh.get('faults'))
bad_s = sorted(bad)
ans0 = ','.join(str(x) for x in phase) + '|' + ','.join(bad_s)
print('ans0 phases:', phase)
print('bad ids sample', bad_s[:10], 'len', len(bad_s))

# ---------- record 1: Anonymous Scans ----------
cl = json.loads(cs[1][1]['clouds.json'])
G = [tuple(p) for p in cl['global']]; scans = cl['scans']; mp = cl['matching_points']
Gset = set(G)
def transforms():
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            yield perm, signs
out = []
for sc in scans:
    pts = [tuple(p) for p in sc['points']]
    sols = []
    for perm, signs in transforms():
        M = lambda p: (signs[0]*p[perm[0]], signs[1]*p[perm[1]], signs[2]*p[perm[2]])
        votes = Counter()
        for l in pts:
            m = M(l)
            for g in G:
                t = (g[0]-m[0], g[1]-m[1], g[2]-m[2])
                votes[t] += 1
        # find translations with >= mp matches
        for t, c in votes.items():
            if c >= mp:
                # verify exact count
                cnt = 0
                for l in pts:
                    m = M(l)
                    if (m[0]+t[0], m[1]+t[1], m[2]+t[2]) in Gset: cnt += 1
                if cnt == mp:
                    sols.append((perm, signs, t))
    print(sc['id'], 'pts', len(pts), 'solutions', len(sols), sols[:4])
    assert len(sols) == 1, sols
    perm, signs, t = sols[0]
    n9 = list(perm) + list(signs) + list(t)
    out.append((sc['id'], n9))
out.sort(key=lambda x: x[0])
ans1 = ';'.join(f"{sid}:" + ','.join(map(str, n9)) for sid, n9 in out)
print('ans1:', ans1)
state['36'] = [ans0, ans1]
json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
try:
    c2 = lib.parse(lib.decrypt(byseq, 37, '\n'.join(state['36']).encode(), b'PI'))
    print('SEQ37 DECRYPT OK', c2[0][0]['record'], '|', c2[1][0]['record'])
except Exception as e:
    print('seq37 FAIL', repr(e))
