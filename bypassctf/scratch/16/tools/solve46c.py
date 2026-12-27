import sys, json, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 46, '\n'.join(state['45']).encode(), b'PI'))
bd = json.loads(cs[1][1]['budgets.json'])
items = bd['items']; B = tuple(bd['budgets']); n = len(items)
print('n', n, 'budgets', B)
def ids(m): return tuple(i for i in range(n) if (m >> i) & 1)
def better(v1, m1, v2, m2):
    if v1 != v2: return v1 > v2
    return ids(m1) < ids(m2)

dp = {(0, 0, 0): (0, 0)}
t0 = time.time()
for i in range(n-1, -1, -1):
    c = items[i]['costs']; v = items[i]['value']
    newdp = dict(dp)
    for (s0, s1, s2), (val, mask) in dp.items():
        n0 = s0 + c[0]; n1 = s1 + c[1]; n2 = s2 + c[2]
        if n0 > B[0] or n1 > B[1] or n2 > B[2]: continue
        nv = val + v; nm = mask | (1 << i)
        cur = newdp.get((n0, n1, n2))
        if cur is None or better(nv, nm, cur[0], cur[1]):
            newdp[(n0, n1, n2)] = (nv, nm)
    dp = newdp
    print('item', i, 'states', len(dp), 'time', round(time.time()-t0, 1), flush=True)
best = None
for st, (val, mask) in dp.items():
    if best is None or better(val, mask, best[0], best[1]):
        best = (val, mask)
val, mask = best
sel = [items[i]['id'] for i in range(n) if (mask >> i) & 1]
print('best value', val, 'ids', sel)
ans1 = f"{val}|{','.join(sel)}"
print('ans1:', ans1)
rel = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/tools/rel46.json'))
state['46'] = [rel['ans0'], ans1]
json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
try:
    c2 = lib.parse(lib.decrypt(byseq, 47, '\n'.join(state['46']).encode(), b'PI'))
    print('SEQ47 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
except Exception as e:
    print('seq47 FAIL', repr(e))
