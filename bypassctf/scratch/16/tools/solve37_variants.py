import sys, json
from collections import defaultdict
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 37, '\n'.join(state['36']).encode(), b'PI'))
net = json.loads(cs[1][1]['network.json'])
sched = {k: tuple(v) for k, v in json.load(open('/home/thinh/ctf/bypassctf/scratch/16/tools/gates37.json')).items()}
nodes = net['nodes']; ni = {n: i for i, n in enumerate(nodes)}
edges = net['edges']
out_edges = defaultdict(list)
for e in edges: out_edges[ni[e[1]]].append(e)
E = net['energy']; R = net['risk']; DL = net['deadline']
pc = net['permit_color']; pd = net['permit_discount']; cf = net['change_fee']
cps = [ni[c] for c in net['checkpoints']]
first_cp, last_cp = cps[0], cps[1]
START, END = 0, len(nodes) - 1

def dep(T, gate):
    p, a, s = sched[gate]
    r = (T - a) % p
    return T if r < s else T + (p - r)

def run(include_change_in_obj=True, include_change_in_answer=True, change_on_first=True):
    # objective: (toll_adj + (change if incl), arrival, path, vid) ; answer cost same as objective cost
    states = [dict() for _ in range(len(nodes))]
    states[START][(0, 0, 0, 0, -1, 0, 0)] = (0, 0, (START,), '')
    # value = (toll, change, path, vid); objective uses toll + include_change*change
    for u in range(len(nodes)):
        st = states[u]
        for key, val in list(st.items()):
            T, en, rk, mask, lc, vs, cpm = key
            tollsum, chgsum, path, vid = val
            for e in out_edges[u]:
                eid, o, d, toll, dur, e_en, e_rk, col, gate = e
                v = ni[d]
                arr = dep(T, gate) + dur
                ne = en + e_en; nr = rk + e_rk
                if arr > DL or ne > E or nr > R: continue
                nmask = mask | (1 << col)
                addchg = cf if (lc != -1 and lc != col) else (cf if (lc == -1 and change_on_first) else 0)
                opts = []
                if vs == 1 and col == pc:
                    opts.append((2, max(0, toll - pd), eid))
                opts.append((vs, toll, ''))
                for nvs, teff, nvid in opts:
                    ncpm = cpm | (1 if v == first_cp else 0) | (2 if v == last_cp else 0)
                    nv = nvs
                    if nvs == 0 and v == first_cp: nv = 1
                    nval = (tollsum + teff, chgsum + addchg, path + (v,), vid if nvid == '' else nvid)
                    nkey = (arr, ne, nr, nmask, col, nv, ncpm)
                    cur = states[v].get(nkey)
                    obj_new = (nval[0] + (nval[1] if include_change_in_obj else 0), arr, nval[2], nval[3])
                    if cur is None:
                        states[v][nkey] = nval
                    else:
                        obj_cur = (cur[0] + (cur[1] if include_change_in_obj else 0), arr, cur[2], cur[3])
                        if obj_new < obj_cur: states[v][nkey] = nval
    best = None
    for key, val in states[END].items():
        T, en, rk, mask, lc, vs, cpm = key
        if mask != 15 or cpm != 3 or vs != 2: continue
        tollsum, chgsum, path, vid = val
        cost_obj = tollsum + (chgsum if include_change_in_obj else 0)
        cost_ans = tollsum + (chgsum if include_change_in_answer else 0)
        cand = (cost_obj, T, path, vid, cost_ans)
        if best is None or cand[:4] < best[:4]: best = cand
    return best

for ic_obj in (True, False):
    for ic_ans in (True, False):
        b = run(ic_obj, ic_ans)
        cost_obj, T, path, vid, cost_ans = b
        route = '>'.join(nodes[i] for i in path)
        print(f"incl_obj={ic_obj} incl_ans={ic_ans}: {route}|{vid}|{cost_ans}|{T} (objcost {cost_obj})")
