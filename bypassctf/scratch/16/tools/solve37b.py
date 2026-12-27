import sys, json
from collections import defaultdict
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 37, '\n'.join(state['36']).encode(), b'PI'))
ge = json.loads(cs[1][1]['gate-experiments.json']); net = json.loads(cs[1][1]['network.json'])
sched = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/tools/gates37.json'))
sched = {k: tuple(v) for k, v in sched.items()}

nodes = net['nodes']; ni = {n: i for i, n in enumerate(nodes)}
edges = net['edges']
out_edges = defaultdict(list)
for e in edges:
    out_edges[ni[e[1]]].append(e)
E = net['energy']; R = net['risk']; DL = net['deadline']
pc = net['permit_color']; pd = net['permit_discount']; cf = net['change_fee']
cps = [ni[c] for c in net['checkpoints']]  # N11=11, N24=24
first_cp = cps[0]; last_cp = cps[1]
START = 0; END = len(nodes) - 1
print('START', nodes[START], 'END', nodes[END], 'checkpoints', net['checkpoints'])

def dep(T, gate):
    p, a, s = sched[gate]
    r = (T - a) % p
    if r < s: return T
    return T + (p - r)

# DP: states[node] dict key (time, energy, risk, mask, lastcolor, vstate, cpmask) -> (cost, path, vid)
# vstate: 0 not granted, 1 granted unused, 2 used
# cpmask: bit0 first cp visited, bit1 second cp visited
states = [dict() for _ in range(len(nodes))]
start_key = (0, 0, 0, 0, -1, 0, 0)
states[START][start_key] = (0, (START,), '')
for u in range(len(nodes)):
    st = states[u]
    if not st: continue
    print('node', u, 'states', len(st), flush=True)
    for key, val in list(st.items()):
        T, en, rk, mask, lc, vs, cpm = key
        cost, path, vid = val
        for e in out_edges[u]:
            eid, o, d, toll, dur, e_en, e_rk, col, gate = e
            v = ni[d]
            t0 = dep(T, gate); arr = t0 + dur
            ne = en + e_en; nr = rk + e_rk
            if arr > DL or ne > E or nr > R: continue
            nmask = mask | (1 << col)
            ncost = cost + (0 if lc == -1 or lc == col else cf)
            # voucher options
            opts = []
            if vs == 1 and col == pc:
                opts.append((2, max(0, toll - pd), eid))
            opts.append((vs, toll, '' if vs != 2 else ''))
            for nvs, t_eff, nvid in opts:
                # cpmask update upon arrival at checkpoints
                ncpm = cpm
                if v == first_cp: ncpm |= 1
                if v == last_cp: ncpm |= 2
                nvstate = nvs
                if nvs == 0 and v == first_cp: nvstate = 1
                nval = (ncost + t_eff, path + (v,), vid if nvid == '' else nvid)
                nkey = (arr, ne, nr, nmask, col, nvstate, ncpm)
                cur = states[v].get(nkey)
                if cur is None or (nval[0], nval[1], nval[2]) < (cur[0], cur[1], cur[2]):
                    states[v][nkey] = nval
# final
best = None
for key, val in states[END].items():
    T, en, rk, mask, lc, vs, cpm = key
    if mask != 15 or cpm != 3 or vs != 2: continue
    if best is None or (val[0], T, val[1], val[2]) < (best[0], best[1], best[2], best[3]):
        best = (val[0], T, val[1], val[2])
print('BEST', best)
if best:
    cost, T, path, vid = best
    route = '>'.join(nodes[i] for i in path)
    ans1 = f"{route}|{vid}|{cost}|{T}"
    print('ans1:', ans1)
    json.dump({'ans1': ans1}, open('/home/thinh/ctf/bypassctf/scratch/16/tools/route37.json', 'w'))
