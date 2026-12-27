import sys, json, hashlib
from collections import defaultdict, Counter
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 39, '\n'.join(state['38']).encode(), b'PI'))

# ---- record 0: Blackout Timetable ----
ge = json.loads(cs[0][1]['gate-experiments.json']); net = json.loads(cs[0][1]['network.json'])
plo, phi = ge['period_range']
sched = {}
for g in ge['gates']:
    obs = g['observations']; need = len(obs) - g['faults']; cands = []
    for p in range(plo, phi+1):
        for a in range(p):
            for s in range(1, p):
                c = sum(1 for t, b in obs if ((1 if (t-a) % p < s else 0) == b))
                if c == need: cands.append((p, a, s))
    assert len(cands) == 1, (g['gate'], cands)
    sched[g['gate']] = cands[0]
print('schedules', sched)
gstr = ';'.join(f"{k}:{v[0]},{v[1]},{v[2]}" for k, v in sorted(sched.items()))

nodes = net['nodes']; ni = {n: i for i, n in enumerate(nodes)}
out_edges = defaultdict(list)
for e in net['edges']: out_edges[ni[e[1]]].append(e)
E = net['energy']; R = net['risk']; DL = net['deadline']
pc = net['permit_color']; pd = net['permit_discount']; cf = net['change_fee']
cps = [ni[c] for c in net['checkpoints']]; first_cp, last_cp = cps[0], cps[1]
START, END = 0, len(nodes)-1

def dep(T, gate):
    p, a, s = sched[gate]; r = (T - a) % p
    return T if r < s else T + (p - r)

states = [dict() for _ in range(len(nodes))]
states[START][(0, 0, 0, 0, -1, 0, 0)] = (0, (START,), '')
for u in range(len(nodes)):
    for key, val in list(states[u].items()):
        T, en, rk, mask, lc, vs, cpm = key
        cost, path, vid = val
        for e in out_edges[u]:
            eid, o, d, toll, dur, e_en, e_rk, col, gate = e
            v = ni[d]
            arr = dep(T, gate) + dur
            ne = en + e_en; nr = rk + e_rk
            if arr > DL or ne > E or nr > R: continue
            nmask = mask | (1 << col)
            ncost = cost + (0 if lc == -1 or lc == col else cf)
            opts = []
            if vs == 1 and col == pc: opts.append((2, max(0, toll - pd), eid))
            opts.append((vs, toll, ''))
            for nvs, teff, nvid in opts:
                ncpm = cpm | (1 if v == first_cp else 0) | (2 if v == last_cp else 0)
                nv = nvs
                if nvs == 0 and v == first_cp: nv = 1
                nval = (ncost + teff, path + (v,), vid if nvid == '' else nvid)
                nkey = (arr, ne, nr, nmask, col, nv, ncpm)
                cur = states[v].get(nkey)
                if cur is None or (nval[0], nval[1], nval[2]) < (cur[0], cur[1], cur[2]):
                    states[v][nkey] = nval
best = None
for key, val in states[END].items():
    T, en, rk, mask, lc, vs, cpm = key
    if mask != 15 or cpm != 3 or vs != 2: continue
    cand = (val[0], T, val[1], val[2])
    if best is None or cand < best: best = cand
print('BEST', best)
cost, T, path, vid = best
ans0 = f"{gstr}|{'>'.join(nodes[i] for i in path)}|{vid}|{cost}|{T}"
print('ans0:', ans0)

# ---- record 1: Signed Road Register ----
ob = json.loads(cs[1][1]['observations.json'])
cons = ob['constraints']; target_sha = ob['answer_sha256']
adj = defaultdict(list)
stations = set()
for a, b, off in cons:
    adj[a].append((b, off)); adj[b].append((a, -off)); stations.add(a); stations.add(b)
stations = sorted(stations)
import random
random.seed(12345)
def attempt():
    # random spanning tree via shuffled edges
    pos = {}
    root = random.choice(stations)
    pos[root] = 0
    # grow via random frontier edges
    frontier = list(adj[root])
    random.shuffle(frontier)
    stack = [root]
    # simple DFS with random neighbor order
    order = [root]; q = [root]
    seen = {root}
    while q:
        u = q.pop()
        nb = adj[u][:]; random.shuffle(nb)
        for v, off in nb:
            if v not in seen:
                seen.add(v); pos[v] = pos[u] + off; q.append(v)
    if len(pos) != len(stations): return None
    sat = sum(1 for a, b, off in cons if pos[b] - pos[a] == off)
    return sat, pos
found = None
for it in range(20000):
    r = attempt()
    if r is None: continue
    sat, pos = r
    if sat == len(cons) - 6:
        order = sorted(stations, key=lambda s: pos[s])
        s = ','.join(order)
        if hashlib.sha256(s.encode()).hexdigest() == target_sha:
            found = (s, pos, it); break
        else:
            # maybe different tie/order; print once
            print('sat 83 but sha mismatch, it', it, s)
if found:
    print('ANS1:', found[0], 'iter', found[2])
    ans1 = found[0]
    state['39'] = [ans0, ans1]
    json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
    try:
        c2 = lib.parse(lib.decrypt(byseq, 40, '\n'.join(state['39']).encode(), b'PI'))
        print('SEQ40 DECRYPT OK', c2[0][0]['record'], '|', c2[1][0]['record'])
    except Exception as e:
        print('seq40 FAIL', repr(e))
else:
    print('road register NOT solved')
