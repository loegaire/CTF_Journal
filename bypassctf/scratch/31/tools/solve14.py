import sys, json, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/31/tools')
import lib
from collections import Counter, defaultdict

byseq = lib.load('/home/thinh/ctf/bypassctf/scratch/31/data/archive.bin')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/31/state.json'))
cs = lib.parse(lib.decrypt(byseq, 14, '\n'.join(state['13']).encode(), b'BA'))
sr = json.loads(cs[0][1]['short-reads.json']); pr = json.loads(cs[0][1]['paired-reads.json'])
reads = sr['reads']; depth = sr['nominal_depth']; L = sr['length']; anchor = sr['anchor']; k = sr['k']
tr = str.maketrans('ACGT', 'TGCA')
def rc(s): return s.translate(tr)[::-1]
canon = lambda s: min(s, rc(s))
cnt = Counter(canon(r) for r in reads)
mult = {c: round(n / depth) for c, n in cnt.items() if round(n / depth) > 0}
cls = sorted(mult); n = len(cls)
feas = json.load(open('/home/thinh/ctf/bypassctf/scratch/31/tools/seq14_x_feas.json'))
x = feas[0][0]; combo = feas[0][1][0]
print('combo', combo)
em = Counter()
for i, c in enumerate(cls):
    m = mult[c]; xi = x[i]
    if xi: em[c] += xi
    if m - xi: em[rc(c)] += m - xi
print('anchor em', em.get(anchor, 0))
# orient bridges
f2s = defaultdict(list); s2f = defaultdict(list)
okall = True
for bi, b in enumerate(pr['bridges']):
    l, r, d = b['left'], b['right'], b['start_distance']
    if combo[bi] == 0: u, v = l, r
    else: u, v = rc(r), rc(l)
    assert em.get(u, 0) > 0 and em.get(v, 0) > 0, (u, v, bi)
    f2s[u].append((v, d)); s2f[v].append((u, d))
W = [None] * L; exp = [None] * L
W[0] = anchor; exp[0] = anchor
adj = defaultdict(Counter)
for i, c in enumerate(cls):
    m = mult[c]; xi = x[i]
    if xi: adj[c[:16]][c[16]] += xi
    if m - xi:
        r = rc(c); adj[r[:16]][r[16]] += m - xi
v0 = anchor[:16]; ch0 = anchor[16]
print('anchor edge count', adj[v0][ch0])
adj[v0][ch0] -= 1
if adj[v0][ch0] == 0: del adj[v0][ch0]
for (vv, d) in f2s.get(anchor, []):
    p = d % L
    if exp[p] is not None and exp[p] != vv: print('conflict exp at', p)
    exp[p] = vv
for (uu, d) in s2f.get(anchor, []):
    p = (-d) % L
    if exp[p] is not None and exp[p] != uu: print('conflict exp at', p)
    exp[p] = uu
sols = []
nodes = [0]
sys.setrecursionlimit(10000)
t0 = time.time()
def dfs(i, v):
    nodes[0] += 1
    if nodes[0] % 200000 == 0 and time.time() - t0 > 300: raise TimeoutError
    if i == L - 1:
        if v == v0:
            tot = sum(sum(ds.values()) for ds in adj.values())
            if tot == 0 and all(exp[j] is None or W[j] == exp[j] for j in range(L)):
                sols.append("".join(W[j][0] for j in range(L)))
        return
    for ch, c in list(adj[v].items()):
        if c <= 0: continue
        w = v + ch
        if exp[i + 1] is not None and exp[i + 1] != w: continue
        W[i + 1] = w; adj[v][ch] -= 1
        if adj[v][ch] == 0: del adj[v][ch]
        oldexp = []; ok = True
        for (vv, d) in f2s.get(w, []):
            p = (i + 1 + d) % L
            if W[p] is not None:
                if W[p] != vv: ok = False; break
            else:
                if exp[p] is not None and exp[p] != vv: ok = False; break
                if exp[p] is None: exp[p] = vv; oldexp.append(p)
        if ok:
            for (uu, d) in s2f.get(w, []):
                p = (i + 1 - d) % L
                if W[p] is not None:
                    if W[p] != uu: ok = False; break
                else:
                    if exp[p] is not None and exp[p] != uu: ok = False; break
                    if exp[p] is None: exp[p] = uu; oldexp.append(p)
        if ok:
            dfs(i + 1, w[1:])
        for p in oldexp: exp[p] = None
        if v not in adj: adj[v] = Counter()
        adj[v][ch] += 1
        W[i + 1] = None
        if time.time() - t0 > 300: raise TimeoutError
try:
    dfs(0, anchor[1:])
except TimeoutError:
    print('TIMEOUT nodes', nodes[0])
print('nodes', nodes[0], 'time', round(time.time() - t0, 1), 'solutions', len(sols))
for s in sols[:5]:
    print('seq:', s)
if sols:
    json.dump(sols[:5], open('/home/thinh/ctf/bypassctf/scratch/31/tools/seq14_sols.json', 'w'))
