import sys, json, random, zlib
from collections import defaultdict
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 60, '\n'.join(state['59']).encode(), b'PI'))

# ---------- record 0: Violet Transit ----------
net = json.loads(cs[0][1]['network.json'])
nodes = net['nodes']; edges = net['edges']; nidx = {n: i for i, n in enumerate(nodes)}
adj = defaultdict(list)
for e in edges: adj[nidx[e[1]]].append(e)
EB, RB, DL = net['energy'], net['risk'], net['deadline']
PC, PD, CF = net['permit_color'], net['permit_discount'], net['change_fee']
cp0, cp1 = nidx[net['checkpoints'][0]], nidx[net['checkpoints'][1]]
END = len(nodes) - 1
print('nodes', len(nodes), 'edges', len(edges), 'cp', cp0, cp1, 'END', END, 'budgets', EB, RB, DL, 'PC/PD/CF', PC, PD, CF)

def depart(t, e):
    period, phase, span = e[8], e[9], e[10]
    r = (t - phase) % period
    return t if r < span else t + (period - r)

def transitions(u, k):
    tt, en, ri, mask, stage, vused, last = k
    res = []
    for e in adj[u]:
        v = nidx[e[2]]
        arr = depart(tt, e) + e[4]
        if arr > DL: continue
        en2 = en + e[5]; ri2 = ri + e[6]
        if en2 > EB or ri2 > RB: continue
        col = e[7]; mask2 = mask | (1 << col)
        st2 = stage
        if v == cp0 and stage == 0: st2 = 1
        if v == cp1:
            if stage == 1: st2 = 2
            else: continue
        fee = 0 if last == 4 else (CF if col != last else 0)
        base = e[3] + fee
        ns = (arr, en2, ri2, mask2, st2, vused, col)
        res.append((v, base, ns, False, e))
        if vused == 0 and stage >= 1 and col == PC:
            ns2 = (arr, en2, ri2, mask2, st2, 1, col)
            res.append((v, max(0, e[3]-PD)+fee, ns2, True, e))
    return res

states = [set() for _ in range(len(nodes))]
s0 = (0, 0, 0, 0, 0, 0, 4)
states[0].add(s0)
for u in range(len(nodes)):
    if not adj[u]: continue
    for k in list(states[u]):
        for (v, delta, ns, used, e) in transitions(u, k):
            states[v].add(ns)
print('total states', sum(len(s) for s in states))
INF = 10**9
BIG = 256  # arrival < 256
V = [dict() for _ in range(len(nodes))]
for u in range(END, -1, -1):
    if u == END:
        for k in states[END]:
            tt, en, ri, mask, stage, vused, last = k
            V[END][k] = tt if (mask == 15 and stage == 2 and vused == 1) else INF
        continue
    for k in states[u]:
        best = INF
        for (v, delta, ns, used, e) in transitions(u, k):
            val = V[v].get(ns, INF)
            if val >= INF: continue
            cand = delta * BIG + val
            if cand < best: best = cand
        V[u][k] = best
v0 = V[0][s0]
print('v0', v0)
E, T = divmod(v0, BIG) if v0 < INF else (None, None)
print('OPT toll', E, 'arrival', T)
# lex node sequence
F = {s0}; cur = 0; path = [0]
while cur != END:
    cand = {}
    for k in F:
        vk = V[cur][k]
        if vk >= INF: continue
        for (v, delta, ns, used, e) in transitions(cur, k):
            vv = V[v].get(ns, INF)
            if vv >= INF: continue
            if delta * BIG + vv == vk:
                cand.setdefault(v, set()).add(ns)
    vmin = min(cand)
    F = cand[vmin]; cur = vmin; path.append(vmin)
    if len(path) > 80: raise RuntimeError('too long')
print('node seq len', len(path), '>'.join(nodes[i] for i in path))
# fix node sequence, find min voucher id among optimal (toll, arrival)
dp = {s0: (0, None)}
for i in range(len(path)-1):
    u = path[i]; w = path[i+1]
    ndp = {}
    for k, (toll, vid) in dp.items():
        for (v, delta, ns, used, e) in transitions(u, k):
            if v != w: continue
            nvid = e[0] if used else vid
            nt = toll + delta
            cur_val = ndp.get(ns)
            if cur_val is None or nt < cur_val[0] or (nt == cur_val[0] and cur_val[1] is not None and nvid is not None and nvid < cur_val[1]):
                ndp[ns] = (nt, nvid)
    dp = ndp
finals = [(toll, vid, k[0]) for k, (toll, vid) in dp.items() if k[3] == 15 and k[4] == 2 and k[5] == 1]
opt = [f for f in finals if f[0] == E and f[2] == T]
print('finals', len(finals), 'optimal', len(opt), opt[:5])
opt.sort(key=lambda x: x[1])
vid = opt[0][1]
ans0 = '>'.join(nodes[i] for i in path) + '|' + vid + '|' + str(E) + '|' + str(T)
print('ans0:', ans0)

# ---------- record 1: Nonlinear Parity ----------
ls = json.loads(cs[1][1]['logic-samples.json'])
W = ls['width']; D = ls['algebraic_degree_bound']; examples = ls['examples']; ct = ls['ciphertext']; crc_t = ls['crc32']
print('width', W, 'degree', D, 'nexamples', len(examples), 'cipher len', len(ct))
# monomials: const, x_i, x_i x_j
mons = [()]
for i in range(W): mons.append((i,))
for i in range(W):
    for j in range(i+1, W): mons.append((i, j))
M = len(mons)
print('nmonomials', M)

def feats(x):
    bits = [(x >> i) & 1 for i in range(W)]
    return [1] + bits + [bits[i] & bits[j] for i in range(W) for j in range(i+1, W)]

X = [feats(x) for x, y in examples]
Yb = [y for x, y in examples]
Ns = len(examples)

def gf2_solve(rows, rhs, nvars):
    # rows: list int bitmask, rhs ints; returns solution mask or None
    Ms = [(rows[i], rhs[i]) for i in range(len(rows))]
    r = 0
    for col in range(nvars):
        p = None
        for i in range(r, len(Ms)):
            if (Ms[i][0] >> col) & 1: p = i; break
        if p is None: continue
        Ms[r], Ms[p] = Ms[p], Ms[r]
        for i in range(len(Ms)):
            if i != r and ((Ms[i][0] >> col) & 1):
                Ms[i] = (Ms[i][0] ^ Ms[r][0], Ms[i][1] ^ Ms[r][1])
        r += 1
    for i in range(r, len(Ms)):
        if Ms[i][0] == 0 and Ms[i][1]: return None
    if r < nvars: return None
    sol = 0
    for i in range(nvars):
        if Ms[i][1]: sol |= 1 << i
    return sol

def rowint(f): return sum(b << i for i, b in enumerate(f))
rows_all = [rowint(f) for f in X]
random.seed(17)
coefs = []
for k in range(W):
    rhs_all = [(y >> k) & 1 for y in Yb]
    best = None
    for it in range(30000):
        ids = random.sample(range(Ns), M)
        sol = gf2_solve([rows_all[i] for i in ids], [rhs_all[i] for i in ids], M)
        if sol is None: continue
        agree = sum(1 for i in range(Ns) if ((rows_all[i] & sol).bit_count() & 1) == rhs_all[i])
        if best is None or agree > best[0]: best = (agree, sol)
        if agree >= Ns - 15: break
    print('bit', k, 'best agree', best[0], '/', Ns)
    coefs.append(best[1])

def eval_anf(coefs, x):
    f = feats(x)
    out = 0
    for k in range(W):
        if (sum(f[i] for i in range(M) if (coefs[k] >> i) & 1) & 1): out |= 1 << k
    return out
P = [eval_anf(coefs, x) for x in range(256)]
print('perm is bijection', sorted(P) == list(range(256)))
inv = {v: i for i, v in enumerate(P)}
msg = bytes(inv[c] for c in ct)
print('msg', msg, 'crc', zlib.crc32(msg) & 0xffffffff, 'given', crc_t, 'ok', zlib.crc32(msg) & 0xffffffff == crc_t)
ans1 = msg.decode('latin1') + '|' + ''.join(f"{P[i]:02x}" for i in range(256))
print('ans1:', ans1[:100], '...')
state['60'] = [ans0, ans1]
json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
try:
    c2 = lib.parse(lib.decrypt(byseq, 61, '\n'.join(state['60']).encode(), b'PI'))
    print('SEQ61 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
except Exception as e:
    print('seq61 FAIL', repr(e))
